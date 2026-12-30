#version 140
// Vertex colors lit by sun, sky and ground light, with shadows, rim light and fog. color.a: 1 = lit, 0 = glowing.
in highp vec3 var_pos;
in mediump vec3 var_normal;
in mediump vec4 var_color;
in highp vec4 var_shadow;
out vec4 out_fragColor;
#include "/vekor/render/light.glsl"
uniform highp sampler2D shadow_map;
uniform fs_uniforms
{
    mediump vec4 tint;          // multiplies the color
    mediump vec4 surface;       // x roughness, y shine, z rim light, w extra glow (flash when hit)
    mediump vec4 sun_dir;       // xyz, w shadow strength
    mediump vec4 sun_color;     // rgb, w exposure
    mediump vec4 horizon;       // rgb, w fog density
    mediump vec4 zenith;
    mediump vec4 sky_color;     // rgb light from above, w size of a shadow texel (0 = no shadows)
    mediump vec4 ground_color;
    highp vec4 cam_pos;
};
float lit_at(vec2 uv, float z) { return z > dot(texture(shadow_map, uv), vec4(1.0, 1.0 / 255.0, 1.0 / 65025.0, 1.0 / 16581375.0)) ? 0.0 : 1.0; }
float shadow()
{
    if (sky_color.w <= 0.0) return 1.0;
    vec3 p = var_shadow.xyz * 0.5 + 0.5;
    vec2 edge = min(p.xy, 1.0 - p.xy);
    if (min(edge.x, edge.y) <= 0.0 || p.z >= 1.0) return 1.0;
    float t = sky_color.w, sum = 0.0;
    for (int i = -1; i <= 1; i++) for (int j = -1; j <= 1; j++) sum += lit_at(p.xy + vec2(float(i), float(j)) * t, p.z - 0.0006);
    float fade = smoothstep(0.0, 0.06, min(edge.x, edge.y));   // no visible border where the shadows end
    return 1.0 - (1.0 - sum / 9.0) * sun_dir.w * fade;
}
void main()
{
    vec3 n = normalize(var_normal), view = cam_pos.xyz - var_pos;
    float dist = length(view); view /= dist;
    vec3 base = pow(var_color.rgb, vec3(2.2)) * tint.rgb;
    float facing = dot(n, sun_dir.xyz);
    vec3 sun = sun_color.rgb * shadow() * smoothstep(0.0, 0.08, facing);
    vec3 around = mix(ground_color.rgb, sky_color.rgb, n.y * 0.5 + 0.5);
    vec3 col = base * (sun * max(facing, 0.0) + around);
    float shine = mix(160.0, 6.0, surface.x);
    col += sun * surface.y * pow(max(dot(n, normalize(view + sun_dir.xyz)), 0.0), shine) * mix(1.6, 0.25, surface.x);
    col += around * surface.z * pow(1.0 - max(dot(n, view), 0.0), 3.0);
    float glow = 1.0 - var_color.a;
    col = mix(col, base * 2.2, glow) + surface.w * vec3(1.0);
    float fog = 1.0 - exp(-pow(dist * horizon.w, 1.5));
    col = mix(col, horizon.rgb, fog * (1.0 - glow * 0.5));
    out_fragColor = vec4(to_screen(col, sun_color.w), 1.0);
}
