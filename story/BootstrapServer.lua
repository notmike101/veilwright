-- GM-only diagnostic. Send no captions through native party notifications.
local box = "Veilwright/"
local pending, enabled
local delivery = Ext.Require("Delivery.lua")

local function controlled(actor)
    return Osi.CharacterGameMaster(actor) == 0 and Osi.CharacterIsPlayer(actor) == 1
        and Osi.CharacterIsControlled(actor) == 1
end

local function owns(job)
    local id, user = delivery.identity(Ext.Entity.GetCharacter(job.actor))
    return id == job.id and user == job.user and controlled(job.actor)
        and Osi.CharacterGetReservedUserID(job.actor) == job.owner
        and Ext.Net.PlayerHasExtender(job.id) == true
end

local function offer(cue)
    local job = pending
    pending = nil
    if not owns(job) then return end
    local seq = delivery.reserve("sent", job.id)
    if not seq then return end
    job.header = job.id .. " " .. job.user .. " " .. seq .. " " .. job.ticket
    job.cue, job.phase, job.deadline = cue, "ready", Ext.Utils.MonotonicTime() + 1500
    pending = job
    Ext.Net.PostMessageToClient(job.actor, "VW_Offer", job.header)
end

-- The transport supplies the sender. Never accept a claimed identity in its place.
Ext.RegisterNetListener("VW_Ready", function(_, message, sender)
    if pending and pending.phase == "ready" and sender == pending.user and message == pending.header then
        pending.phase = "send"
    end
end)
Ext.RegisterNetListener("VW_Shown", function(_, message, sender)
    if pending and pending.phase == "receipt" and sender == pending.user and message == pending.header then
        pending.phase = "confirm"
    end
end)

Ext.Events.SessionLoading:Subscribe(function()
    enabled, pending = false, nil
end)

local listen = Ext.Osiris.RegisterListener
listen("GameModeStarted", 2, "after", function(mode, editor)
    enabled, pending = mode == "GameMaster" and editor == 0, nil
end)
listen("UserDisconnected", 3, "before", function() pending = nil end)
listen("CharacterReservedUserIDChanged", 3, "before", function(actor)
    if pending and actor == pending.actor then pending = nil end
end)

listen("CharacterUsedItem", 2, "after", function(actor, item)
    if not enabled or pending or not controlled(actor)
        or Osi.ItemIsContainer(item) ~= 1 or Osi.ItemIsInInventory(item) ~= 0
        or Osi.ItemIsLocked(item) ~= 0 or Osi.ObjectGetFlag(actor, "VW_E002") ~= 0 then return end

    local owner = Osi.CharacterGetReservedUserID(actor)
    local id, user = delivery.identity(Ext.Entity.GetCharacter(actor))
    local kind = Osi.ItemIsDestructible(item)
    if not id or not owner or (kind ~= 0 and kind ~= 1) then return end
    if Ext.Net.PlayerHasExtender(id) ~= true then return end
    local arm = Ext.IO.LoadFile(box .. "arm.txt")
    if not arm or #arm ~= 32 or not arm:match("^[0-9a-f]+$") then return end
    -- Consume before requesting. A reload must not accept a previous worker's reply.
    if not Ext.IO.SaveFile(box .. "arm.txt", "-") or Ext.IO.LoadFile(box .. "arm.txt") ~= "-" then return end
    local now = Ext.Utils.MonotonicTime()
    pending = {
        actor = actor, owner = owner, id = id, user = user, ticket = arm, poll = now, deadline = now + 2000,
        request = "VW1 lab " .. arm .. " 1 owner VW-E002 " .. (kind == 1 and "1" or "0")
    }
    Osi.ObjectSetFlag(actor, "VW_E002", 0)
    if not Ext.IO.SaveFile(box .. "request.txt", pending.request) then offer("F") end
end)

Ext.Events.Tick:Subscribe(function()
    if not pending then return end
    if not Ext.Osiris.IsCallable() then pending = nil; return end
    local now = Ext.Utils.MonotonicTime()
    local job = pending
    if job.phase then
        if now >= job.deadline or not owns(job) then pending = nil; return end
        if job.phase == "send" then
            job.phase = "receipt"
            Ext.Net.PostMessageToClient(job.actor, "VW_Cue", job.header .. " " .. job.cue)
            Ext.IO.SaveFile(box .. "dispatch.txt", job.request .. " " .. job.cue)
        elseif job.phase == "confirm" then
            pending = nil
            Ext.IO.SaveFile(box .. "client.txt", job.request .. " " .. job.cue)
        end
        return
    end
    if now >= pending.deadline then return offer("F") end
    if now < pending.poll then return end
    pending.poll = now + 50
    local reply = Ext.IO.LoadFile(box .. "reply.txt")
    if Ext.Utils.MonotonicTime() >= pending.deadline then return offer("F") end
    if reply == pending.request .. " A" then offer("A")
    elseif reply == pending.request .. " B" then offer("B") end
end)
