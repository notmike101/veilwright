-- Diagnostic only. A local speech worker may act on a receipt matching its own request.
Ext.RegisterNetListener("VW_Cue", function(_, message)
    if type(message) ~= "string" or #message > 96 then return end
    local ticket = message:match("^VW1 lab ([0-9a-f]+) 1 owner VW%-E002 [01] [AB]$")
    if ticket and #ticket == 32 and Ext.IO.LoadFile("Veilwright/reply.txt") == message then
        Ext.IO.SaveFile("Veilwright/client.txt", message)
    end
end)
