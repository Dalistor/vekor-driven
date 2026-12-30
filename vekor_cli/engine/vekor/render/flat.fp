#version 140
// 2D drawings: plain colors, no light
in mediump vec4 var_color;
out vec4 out_fragColor;
uniform fs_uniforms { mediump vec4 tint; };
void main() { out_fragColor = vec4(var_color.rgb * tint.rgb, 1.0); }
