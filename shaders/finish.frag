#version 330
uniform sampler2D surface, overlay;
uniform float exposure, size, halo, labelFade;
in vec2 uv;
out vec4 frag;
vec3 gloss(float l){
    vec2 h=vec2(.48)*exp2(l)/vec2(textureSize(surface,0));
    return .25*(textureLod(surface,uv+h,l).rgb+
      textureLod(surface,uv-h,l).rgb+
      textureLod(surface,uv+vec2(h.x,-h.y),l).rgb+
      textureLod(surface,uv+vec2(-h.x,h.y),l).rgb);
}
void main(){
    vec3 v=textureLod(surface,uv,0.).rgb;
    vec3 b=.22*gloss(2.+size)+.23*gloss(4.+size)+.38*gloss(6.+size);
    vec2 q=(uv-.5)*vec2(1.777778,1.);
    float r=length(q);
    vec3 tex=v*1.38+b;
    tex+=vec3(.018,.68,1.)*halo*(3.*exp(-r*95.)+.35*exp(-r*13.)+.28*exp(-abs(q.y)*490.-abs(q.x)*14.));
    tex+=vec3(1.)*halo*3.6*exp(-r*310.);
    tex=vec3(1.)-exp(-tex*exposure);
    tex=pow(max(tex,vec3(0.)),vec3(.79,.87,.93));
    float matte=smoothstep(.025,.19,uv.y)*smoothstep(.0,.14,1.-uv.y);
    tex*=mix(1.,.04+.96*matte,labelFade);
    // Static sub-code-value dither suppresses gradient contouring in the SDR plate.
    float noise=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))-.5;
    tex+=noise/255.*smoothstep(.0,.04,tex.b);
    vec4 info=texture(overlay,vec2(uv.x,1.-uv.y));
    frag=vec4(mix(tex,info.rgb,info.a),1.);
}
