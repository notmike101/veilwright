-- One offline observation. The trusted adapter supplies a pinned expectation and
-- brackets one use. Native hook order and item identity remain to be proven.
local ticket, expected, flag = ...
assert(type(ticket) == "string" and #ticket == 32 and ticket:match("^[0-9a-f]+$"))
assert(type(expected) == "string" and #expected == 36 and expected:match("^[0-9a-f-]+$"))
assert(type(flag) == "string" and flag:match("^VW_Open_Pressure_[ABC]%d%d$"))
local delivery = Ext.Require("Delivery.lua")
local phase, job = "waiting", nil

local function cancel()
    phase, job = "closed", nil
end

local function valid(value)
    if not job or not Ext.Osiris.IsCallable() or Ext.Utils.MonotonicTime() >= job.deadline then return false end
    local actor = job.actor
    local id, user = delivery.identity(Ext.Entity.GetCharacter(actor))
    return id == job.id and user == job.user and Ext.Net.PlayerHasExtender(id) == true
        and Osi.CharacterGetReservedUserID(actor) == job.owner
        and Osi.CharacterGameMaster(actor) == 0 and Osi.CharacterIsPlayer(actor) == 1
        and Osi.CharacterIsControlled(actor) == 1 and Osi.ItemIsLocked(expected) == 0
        and Osi.ItemIsInInventory(expected) == 0 and Osi.ObjectGetFlag(actor, flag) == value
end

local function before(actor, item)
    if phase ~= "armed" or item ~= expected or not Ext.Osiris.IsCallable() then return cancel() end
    local id, user = delivery.identity(Ext.Entity.GetCharacter(actor))
    local owner = Osi.CharacterGetReservedUserID(actor)
    if not id or type(owner) ~= "number" or owner < 0 then return cancel() end
    job = {actor=actor, id=id, user=user, owner=owner, deadline=Ext.Utils.MonotonicTime()+1500}
    if not valid(0) then return cancel() end
    phase = "observing"
end

local function after(actor, item)
    if phase ~= "observing" or actor ~= job.actor or item ~= expected or not valid(1) then return cancel() end
    local seq = delivery.reserve("sent", job.id)
    if not seq or not valid(1) then return cancel() end
    job.header = job.id .. " " .. job.user .. " " .. seq .. " " .. ticket
    phase = "offered"
    Ext.Net.PostMessageToClient(job.id, "VW_Offer", job.header)
end

Ext.RegisterNetListener("VW_Ready", function(_, message, sender)
    if phase == "offered" and sender == job.user and message == job.header then
        if not valid(1) then return cancel() end
        job.sender, phase = sender, "ready"
    end
end)
Ext.Osiris.RegisterListener("GameModeStarted", 2, "after", function(mode, editor)
    if phase ~= "waiting" or mode ~= "GameMaster" or editor ~= 0 then return cancel() end
    phase = "armed"
end)
Ext.Events.SessionLoading:Subscribe(cancel)
Ext.Osiris.RegisterListener("UserDisconnected", 3, "before", cancel)
Ext.Osiris.RegisterListener("CharacterReservedUserIDChanged", 3, "before", cancel)
Ext.Events.Tick:Subscribe(function()
    if job and not valid(phase == "observing" and 0 or 1) then cancel() end
end)

local function take()
    if phase ~= "ready" then return nil end
    if not valid(1) then cancel(); return nil end
    local accepted = job
    cancel()
    return accepted.header, accepted.sender, accepted.owner, expected, flag
end

return {before=before, after=after, take=take}
