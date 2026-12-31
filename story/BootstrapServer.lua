-- GM-only, single-use diagnostic. Actor and item identifiers never leave the server.
local box = "Veilwright/"
local pending, enabled
local captions = {
    A = "VW-E002 / VW-R002A - Lift it softly.",
    B = "VW-E002 / VW-R002B - Lift it firmly.",
    F = "VW-E002 / VW-F002 - Signal received."
}

local function controlled(actor)
    return Osi.CharacterGameMaster(actor) == 0 and Osi.CharacterIsPlayer(actor) == 1
        and Osi.CharacterIsControlled(actor) == 1
end

local function finish(cue)
    local job = pending
    pending = nil
    if controlled(job.actor) and Osi.CharacterGetReservedUserID(job.actor) == job.owner then
        Osi.ShowNotification(job.actor, captions[cue])
        Ext.IO.SaveFile(box .. "dispatch.txt", job.request .. " " .. cue)
        if cue ~= "F" then
            Ext.Net.PostMessageToClient(job.actor, "VW_Cue", job.request .. " " .. cue)
        end
    end
end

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
    local kind = Osi.ItemIsDestructible(item)
    if not owner or (kind ~= 0 and kind ~= 1) then return end
    local arm = Ext.IO.LoadFile(box .. "arm.txt")
    if not arm or #arm ~= 32 or not arm:match("^[0-9a-f]+$") then return end
    -- Consume before requesting. A reload must not accept a previous worker's reply.
    if not Ext.IO.SaveFile(box .. "arm.txt", "-") or Ext.IO.LoadFile(box .. "arm.txt") ~= "-" then return end
    local now = Ext.Utils.MonotonicTime()
    pending = {
        actor = actor, owner = owner, poll = now, deadline = now + 2000,
        request = "VW1 lab " .. arm .. " 1 owner VW-E002 " .. (kind == 1 and "1" or "0")
    }
    Osi.ObjectSetFlag(actor, "VW_E002", 0)
    if not Ext.IO.SaveFile(box .. "request.txt", pending.request) then finish("F") end
end)

Ext.Events.Tick:Subscribe(function()
    if not pending then return end
    if not Ext.Osiris.IsCallable() then pending = nil; return end
    local now = Ext.Utils.MonotonicTime()
    if now >= pending.deadline then return finish("F") end
    if now < pending.poll then return end
    pending.poll = now + 50
    local reply = Ext.IO.LoadFile(box .. "reply.txt")
    if Ext.Utils.MonotonicTime() >= pending.deadline then return finish("F") end
    if reply == pending.request .. " A" then finish("A")
    elseif reply == pending.request .. " B" then finish("B") end
end)
