#version 140
// Depth packed in four 8 bit channels: works on every graphics card
in highp vec2 var_depth;
out vec4 out_fragColor;
void main()
{
    highp float d = min(var_depth.x / var_depth.y * 0.5 + 0.5, 0.99999);
    highp vec4 e = fract(d * vec4(1.0, 255.0, 65025.0, 16581375.0));
    out_fragColor = e - e.yzww * vec4(1.0 / 255.0, 1.0 / 255.0, 1.0 / 255.0, 0.0);
}
