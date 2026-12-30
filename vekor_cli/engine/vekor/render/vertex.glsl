// Vertices of the forge (vekor/forge/picture.lua): positions in 16 bits, normals and colors in 8, all as bytes 0..255
vec3 place(highp vec4 high, highp vec4 low) { return (high.xyz * 256.0 + low.xyz - 32768.0) * ((1.0 + low.w / 256.0) * exp2(high.w - 64.0)); }
