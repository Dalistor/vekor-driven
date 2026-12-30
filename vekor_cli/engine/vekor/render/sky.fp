#version 140
in highp vec3 var_ray;
out vec4 out_fragColor;
#include "/vekor/render/light.glsl"
uniform fs_uniforms
{
    mediump vec4 sun_dir;
    mediump vec4 sun_color;     // w exposure
    mediump vec4 horizon;
    mediump vec4 zenith;
    highp vec4 sky_look;        // x clouds, y stars, z time
};
float hash(vec2 p) { p = fract(p * vec2(0.1031, 0.1137)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x); }
float noise(vec2 p)
{
    vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
    return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
void main()
{
    vec3 d = normalize(var_ray);
    float up = max(d.y, 0.0), toward = max(dot(d, sun_dir.xyz), 0.0);
    vec3 col = mix(horizon.rgb, zenith.rgb, 1.0 - exp(-up * 4.0));
    col += sun_color.rgb * (pow(toward, 8.0) * 0.12 + pow(toward, 1200.0) * 6.0);
    if (d.y > 0.02)
    {
        vec2 p = d.xz / (d.y + 0.12);
        vec2 cell = floor(p * 60.0); float s = hash(cell);
        col += sky_look.y * step(0.985, s) * smoothstep(0.4, 0.0, length(fract(p * 60.0) - 0.5)) * smoothstep(0.02, 0.25, d.y) * (0.6 + 0.4 * sin(sky_look.z * 2.0 + s * 900.0));
        vec2 q = p * 1.3 + sky_look.z * 0.012;
        float c = noise(q) * 0.5 + noise(q * 2.1 + 5.0) * 0.27 + noise(q * 4.3 + 9.0) * 0.15 + noise(q * 8.7) * 0.08;
        c = smoothstep(1.0 - sky_look.x * 0.75, 1.15 - sky_look.x * 0.45, c + 0.12) * smoothstep(0.02, 0.22, d.y);
        col = mix(col, horizon.rgb * 0.75 + sun_color.rgb * 0.22, c * 0.8);
    }
    out_fragColor = vec4(to_screen(col, sun_color.w), 1.0);
}
