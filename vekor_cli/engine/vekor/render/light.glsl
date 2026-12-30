// Final picture: soft highlights (Narkowicz ACES fit), then display encoding
vec3 to_screen(vec3 c, float exposure)
{
    c *= exposure;
    c = clamp((c * (2.51 * c + 0.03)) / (c * (2.43 * c + 0.59) + 0.14), 0.0, 1.0);
    return pow(c, vec3(1.0 / 2.2));
}
