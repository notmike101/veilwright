-- DOS2 v60 uses the unassigned signed UserId for server-originated client events.
local SERVER = -65536
local delivery = Ext.Require("Delivery.lua")
local captions = {
    A = "VW-E002 / VW-R002A - Lift it softly.",
    B = "VW-E002 / VW-R002B - Lift it firmly.",
    F = "VW-E002 / VW-F002 - Signal received."
}
local pending

-- Only fixed stage names. This diagnostic is never read as a receipt.
local function stage(name)
    pcall(Ext.IO.SaveFile, "Veilwright/stage.txt", name)
end

local function receiver()
    if Ext.Client.GetGameState() ~= "Running" then return nil, nil, "state" end
    local manager = Ext.Entity.GetPlayerManager()
    if not manager or manager.IsDisconnecting ~= false then return nil, nil, "manager" end
    local slot
    for _, data in pairs(manager.ClientPlayerData) do
        if slot then return nil, nil, "split" end
        slot = data
    end
    if not slot then return nil, nil, "empty" end
    return delivery.identity(Ext.Entity.GetCharacter(slot.CharacterNetId))
end

Ext.Events.GameStateChanged:Subscribe(function() pending = nil end)
Ext.Events.SessionLoading:Subscribe(function() pending = nil end)

Ext.RegisterNetListener("VW_Offer", function(_, message, sender)
    if sender ~= SERVER then return stage("sender") end
    if type(message) ~= "string" or #message > 96 then return stage("frame") end
    local target, user, seq, ticket = message:match("^([a-f0-9-]+) (%d+) ([1-9]%d*) ([a-f0-9]+)$")
    if not ticket or #ticket ~= 32 or #seq > 9 then return stage("frame") end
    local ok, id, owner, reason = pcall(receiver)
    if not ok then return stage("lookup") end
    if not id then return stage(reason or "character") end
    if id ~= target then return stage("target") end
    if tostring(owner) ~= user then return stage("owner") end
    if not delivery.reserve("seen", id, tonumber(seq)) then return stage("sequence") end
    pending = {id = id, user = owner, header = message, deadline = Ext.Utils.MonotonicTime() + 1500}
    Ext.Net.PostMessageToServer("VW_Ready", message)
    stage("ready")
end)

Ext.RegisterNetListener("VW_Cue", function(_, message, sender)
    local job = pending
    if not job or sender ~= SERVER or type(message) ~= "string" or #message > 98 then return end
    local cue = message:sub(-1)
    if not captions[cue] or message ~= job.header .. " " .. cue then return end
    pending = nil
    local id, user = receiver()
    if id ~= job.id or user ~= job.user or Ext.Utils.MonotonicTime() >= job.deadline then return end
    local ok, shown = pcall(function()
        local ui = Ext.UI.GetByPath("Public/Game/GUI/notification.swf")
        local root = ui and ui:GetRoot()
        if not root or not root.setNotification then return false end
        return root.setNotification(captions[cue], "", 4, true) ~= false
    end)
    if ok and shown then Ext.Net.PostMessageToServer("VW_Shown", job.header) end
    stage(ok and shown and "shown" or "ui")
end)

stage("loaded")
