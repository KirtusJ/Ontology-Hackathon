#version 330
in float energy;
out vec4 frag;
void main(){
    vec2 xy=gl_PointCoord-.5;
    float t=dot(xy,xy);
    frag=vec4((vec3(.6,1.,1.)*exp(-35.*t)+vec3(.02,.26,.48)*exp(-9.*t))*energy,1.);
}
