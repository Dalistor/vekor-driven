-- What the scene render script draws from. The game writes it every frame (needs script.shared_state = 1 in game.project).
return {
	position = vmath.vector3(0, 6, 10), rotation = vmath.quat(), fov = math.rad(50), near = 0.1, far = 400,
	focus = vmath.vector3(),          -- center of the area with shadows
	shadow_range = 26,                -- half size of that area, in meters
	shadow_size = 2048,               -- 0 turns the shadows off
	environment = nil,                -- table from environment.lua
	time = 0,
}
