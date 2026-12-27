#version 330
in vec4 xyzL;
uniform mat3 camera;
uniform float pixel, reveal;
out float energy;
void main(){
    vec3 p=xyzL.xyz;
    vec3 d=camera*p;
    gl_Position=vec4(d.x*.5625,d.y,-d.z*.5,1.);
    gl_PointSize=pixel*(1.8+3.0*xyzL.w)*(1.+.65*reveal);
    float fade=1.-smoothstep(.58,1.22,length(d));
    energy=xyzL.w*fade*fade*(.15+1.15*smoothstep(-.14,.25,d.z))*(1.+.86*reveal);
}
