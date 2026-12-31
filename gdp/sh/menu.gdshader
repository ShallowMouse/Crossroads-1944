shader_type canvas_item;
// what lies behind the menus: the live scene, pushed back
uniform sampler2D scr : hint_screen_texture, filter_linear_mipmap, repeat_disable;
uniform float blur = 0.0;
uniform float dim = 0.0;
uniform float side = 0.0;
uniform float fade = 0.0;
void fragment() {
	vec2 u = SCREEN_UV; vec3 c;
	if (blur > .05) {
		vec2 r = SCREEN_PIXEL_SIZE * exp2(blur) * .75; c = vec3(0.);
		for (int i = 0; i < 12; i++) { float a = float(i) * 2.39996, d = sqrt((float(i) + .5) / 12.) * 2.2; c += textureLod(scr, u + vec2(cos(a), sin(a)) * d * r, blur).rgb; }
		c /= 12.;
	} else c = textureLod(scr, u, 0.).rgb;
	float l = dot(c, vec3(.2126, .7152, .0722));
	c = mix(c, vec3(l) * vec3(.97, 1., .93), .30 * clamp(dim * 1.6 + side * .5, 0., 1.));
	c *= 1. - dim;
	c *= mix(1., mix(.10, 1., smoothstep(0., .60, UV.x + (UV.y - .5) * .10)), side);
	c *= mix(1., mix(.45, 1., smoothstep(1.02, .70, UV.y)), side);
	c *= 1. - fade;
	COLOR = vec4(c, 1.);
}
