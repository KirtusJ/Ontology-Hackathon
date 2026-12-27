#version 330
in vec3 bary;
in vec3 A, B, C, signs, offset;
uniform float scale;
uniform mat3 camera;
out vec3 P, d, loc;
void main(){
    vec3 q=clamp(bary.x*A+bary.y*B+bary.z*C,0.,1.);
    vec3 qc=clamp(bary.x*(1.-A)+bary.y*(1.-B)+bary.z*(1.-C),0.,1.);
    vec3 u=signs*2.*atan(sqrt(q),sqrt(qc));
    P=(u+offset)/scale;
    loc=u;
    d=camera*P;
    // Orthographic projection. Large z is closest.
    gl_Position=vec4(d.x*0.5625,d.y,-d.z*.5,1.);
}
