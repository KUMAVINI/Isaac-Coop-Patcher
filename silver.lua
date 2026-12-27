local patch = RegisterMod("Isaac Coop Silver Room", 1)
local wrapper

patch:AddCallback(ModCallbacks.MC_POST_GAME_STARTED, function()
    local treasure = CoopEnhanced and CoopEnhanced.CoopTreasure
    local original = treasure and treasure.GetRoomAssignment
    local silver = treasure and treasure.RoomTypes and treasure.RoomTypes.SilverRoom
    if type(original) ~= "function" or not silver or type(silver.Function) ~= "function" then
        Isaac.DebugString("[Isaac Coop] Co-op Treasure unavailable")
        return
    end
    if original == wrapper then return end
    wrapper = function(roomType, getSingle)
        if roomType == silver.Type and silver.Function() then
            Isaac.DebugString("[Isaac Coop] Silver Room: vanilla pedestals")
            return treasure.Enums.AssignmentTypes.Disabled, false
        end
        return original(roomType, getSingle)
    end
    treasure.GetRoomAssignment = wrapper
    Isaac.DebugString("[Isaac Coop] Silver Room guard active")
end)
