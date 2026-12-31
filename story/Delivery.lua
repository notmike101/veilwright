-- Single writer per role and controlled character. Gaps are safe after interrupted offers.
local delivery = {}

function delivery.identity(character)
    if not character or character.IsPlayer ~= true then return end
    local id, user = character.MyGuid, character.UserID
    if type(id) ~= "string" or #id ~= 36 or type(user) ~= "number" or user < 0 then return end
    if id == "00000000-0000-0000-0000-000000000000"
        or id:gsub("%x", "x") ~= "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx" then return end
    return id:lower(), user
end

function delivery.reserve(role, id, wanted)
    local path = "Veilwright/" .. role .. "-" .. id .. ".txt"
    local raw = Ext.IO.LoadFile(path)
    if raw == nil and not Ext.IO.IsFile(path) then raw = "0" end
    if not raw or #raw > 9 or not raw:match("^%d+$") then return end
    local current = tonumber(raw)
    local seq = wanted or (current + 1)
    if seq <= current or seq > 999999999 then return end
    local value = tostring(seq)
    if Ext.IO.SaveFile(path, value) and Ext.IO.LoadFile(path) == value then return seq end
end

return delivery
