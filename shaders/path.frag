#version 330
in float glow;
out vec4 frag;
void main(){
    frag=vec4(vec3(.05,.72,1.)*glow,1.);
}
