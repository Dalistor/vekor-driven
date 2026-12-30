-- Repeatable random numbers: the same seed always gives the same game (tests, replays, daily levels).
local M = {}
local Rng = {}
Rng.__index = Rng
local MOD = 2147483647

function M.new(seed) return setmetatable({ state = math.floor(math.abs(seed or 1)) % (MOD - 1) + 1 }, Rng) end
function Rng:next() self.state = self.state * 48271 % MOD; return (self.state - 1) / (MOD - 1) end
function Rng:range(low, high) return low + (high - low) * self:next() end
function Rng:int(low, high) return math.min(high, low + math.floor(self:next() * (high - low + 1))) end
function Rng:pick(list) return list[self:int(1, #list)] end
return M
