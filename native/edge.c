#define _GNU_SOURCE
#include <wayland-client.h>
#include "layer.h"
#include <stdlib.h>
#include <poll.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/mman.h>
#include <unistd.h>
#include <signal.h>
#include <time.h>
#include <linux/input-event-codes.h>
static struct wl_compositor *co;
static struct wl_shm *sh;
static struct zwlr_layer_shell_v1 *ls;
static struct wl_seat *seat;
static struct wl_pointer *pointer;
static struct wl_buffer *buf;
static int ready;
struct out {uint32_t id; struct wl_output *o; struct wl_surface *s; struct zwlr_layer_surface_v1 *l; char name[48];};
static struct out outs[12];
static struct out *hover;
static struct wl_buffer *frames[12];
static int frame=12;
static void paint(struct out *o,struct wl_buffer *f){
 if(!o || !o->s)return;
 wl_surface_attach(o->s,f,0,0);wl_surface_damage(o->s,0,0,252,116);wl_surface_commit(o->s);
}
static void launch(const char *arg) {
 if(!fork()){signal(SIGCHLD,SIG_DFL);setsid();
   char exe[4096];snprintf(exe,sizeof exe,"%s/.local/bin/aurora",getenv("HOME"));
   if(!strcmp(arg,"wheel")){
     snprintf(exe,sizeof exe,"%s/.local/bin/aurora-orbit",getenv("HOME"));
     execl(exe,exe,arg,hover?hover->name:"",NULL);
   } else execl(exe,exe,arg,NULL);_exit(1);
 }
}
static void button(void*d,struct wl_pointer*p,uint32_t serial,uint32_t time,uint32_t code,uint32_t state){
 if(state!=WL_POINTER_BUTTON_STATE_PRESSED)return;
 if(code==BTN_LEFT)launch("wheel");
 if(code==BTN_RIGHT)launch("menu");
 if(code==BTN_MIDDLE)launch("minimal");
}
static void axis(void*d,struct wl_pointer*p,uint32_t time,uint32_t ax,wl_fixed_t value){
 static uint32_t last;
 if(ax==WL_POINTER_AXIS_VERTICAL_SCROLL && value && (!last || time-last>950)){
   last=time;launch(value>0?"next":"prev");
 }
}
static void enter(void*d,struct wl_pointer*p,uint32_t serial,struct wl_surface*s,wl_fixed_t x,wl_fixed_t y){
 for(int i=0;i<12;i++)if(outs[i].s==s){hover=&outs[i];frame=0;break;}
}
static void leave(void*d,struct wl_pointer*p,uint32_t serial,struct wl_surface*s){paint(hover,buf);hover=NULL;frame=12;}
static void motion(void*d,struct wl_pointer*p,uint32_t t,wl_fixed_t x,wl_fixed_t y){}
static const struct wl_pointer_listener pl={enter,leave,motion,button,axis};
static void capabilities(void*d,struct wl_seat*s,uint32_t caps){
 if((caps&WL_SEAT_CAPABILITY_POINTER)&& !pointer){
 pointer=wl_seat_get_pointer(s);wl_pointer_add_listener(pointer,&pl,NULL);}
 if(!(caps&WL_SEAT_CAPABILITY_POINTER)&&pointer){wl_pointer_release(pointer);pointer=NULL;}
}
static void sn(void*d,struct wl_seat*s,const char*n){}
static const struct wl_seat_listener sl={capabilities,sn};
static void config(void*d,struct zwlr_layer_surface_v1*l,uint32_t serial,uint32_t w,uint32_t h){
 struct out *o=d;
 zwlr_layer_surface_v1_ack_configure(l,serial);
 wl_surface_attach(o->s,buf,0,0);wl_surface_damage(o->s,0,0,252,116);wl_surface_commit(o->s);
}
static void close_layer(void*d,struct zwlr_layer_surface_v1*l){
 struct out *o=d;if(hover==o){hover=NULL;frame=12;}zwlr_layer_surface_v1_destroy(l);wl_surface_destroy(o->s);o->s=NULL;o->l=NULL;
}
static const struct zwlr_layer_surface_v1_listener ll={config,close_layer};
static void setup(struct out *o){
 if(!ready||o->s||!o->o||(strcmp(o->name,"@SECONDARY@")&&strcmp(o->name,"@PRIMARY@")))return;
 o->s=wl_compositor_create_surface(co);
 o->l=zwlr_layer_shell_v1_get_layer_surface(ls,o->s,o->o,ZWLR_LAYER_SHELL_V1_LAYER_BOTTOM,"aurora-crest");
 zwlr_layer_surface_v1_add_listener(o->l,&ll,o);
 zwlr_layer_surface_v1_set_size(o->l,252,116);
 zwlr_layer_surface_v1_set_anchor(o->l,ZWLR_LAYER_SURFACE_V1_ANCHOR_TOP|ZWLR_LAYER_SURFACE_V1_ANCHOR_LEFT);
 zwlr_layer_surface_v1_set_exclusive_zone(o->l,-1);
 zwlr_layer_surface_v1_set_margin(o->l,297,0,0,179);
 wl_surface_commit(o->s);
}
static void geom(void*d,struct wl_output*o,int32_t x,int32_t y,int32_t w,int32_t h,int32_t sub,const char*m,const char*n,int32_t tr){}
static void mode(void*d,struct wl_output*o,uint32_t flags,int32_t w,int32_t h,int32_t r){}
static void done(void*d,struct wl_output*o){setup(d);}
static void scale(void*d,struct wl_output*o,int32_t k){}
static void name(void*d,struct wl_output*o,const char*n){struct out*t=d;snprintf(t->name,sizeof t->name,"%s",n);}
static void desc(void*d,struct wl_output*o,const char*n){}
static const struct wl_output_listener ol={geom,mode,done,scale,name,desc};
static void reg(void*d,struct wl_registry*r,uint32_t id,const char*i,uint32_t v){
 if(!strcmp(i,"wl_compositor"))co=wl_registry_bind(r,id,&wl_compositor_interface,3);
 if(!strcmp(i,"wl_shm"))sh=wl_registry_bind(r,id,&wl_shm_interface,1);
 if(!strcmp(i,"zwlr_layer_shell_v1"))ls=wl_registry_bind(r,id,&zwlr_layer_shell_v1_interface,1);
 if(!strcmp(i,"wl_seat")&&!seat){seat=wl_registry_bind(r,id,&wl_seat_interface,4);wl_seat_add_listener(seat,&sl,NULL);}
 if(!strcmp(i,"wl_output")&&v>=4)for(int j=0;j<12;j++)if(!outs[j].o){
   struct out*o=&outs[j];o->id=id;o->o=wl_registry_bind(r,id,&wl_output_interface,4);wl_output_add_listener(o->o,&ol,o);break;
 }
}
static void rm(void*d,struct wl_registry*r,uint32_t id){
 for(int j=0;j<12;j++)if(outs[j].id==id){struct out*o=&outs[j];if(o->l)close_layer(o,o->l);wl_output_release(o->o);memset(o,0,sizeof *o);}
}
static const struct wl_registry_listener rl={reg,rm};
int main(){
 signal(SIGCHLD,SIG_IGN);
 struct wl_display*display=wl_display_connect(NULL);if(!display)return 1;
 wl_registry_add_listener(wl_display_get_registry(display),&rl,NULL);
 wl_display_roundtrip(display);wl_display_roundtrip(display);
 if(!ls||!co||!sh||!seat)return 2;
 int fd=memfd_create("crest",MFD_CLOEXEC);
 if(fd<0||ftruncate(fd,252*116*4))return 3;
 struct wl_shm_pool *pool=wl_shm_create_pool(sh,fd,252*116*4);
 buf=wl_shm_pool_create_buffer(pool,0,252,116,252*4,WL_SHM_FORMAT_ARGB8888);
 wl_shm_pool_destroy(pool);close(fd);
 const int size=252*116*4;
 fd=memfd_create("aurora-orbit",MFD_CLOEXEC);
 if(fd<0||ftruncate(fd,12*size))return 4;
 uint32_t *pix=mmap(NULL,12*size,PROT_WRITE,MAP_SHARED,fd,0);
 if(pix==MAP_FAILED)return 5;
 pool=wl_shm_create_pool(sh,fd,12*size);
 for(int j=0;j<12;j++){
  frames[j]=wl_shm_pool_create_buffer(pool,j*size,252,116,252*4,WL_SHM_FORMAT_ARGB8888);
  double phase=(j+1)/12.;
  for(int y=0;y<116;y++)for(int x=0;x<252;x++){
   double a=atan2(y-58,x-126)+3.141593;
   double d=fabs(hypot(x-126,y-58)-45-6*phase);
   if(d<1.6 && fmod(a+phase*.6,1.570796)<.83 && a<6.284*phase){
    unsigned v=(1.6-d)*74;
    pix[j*252*116+y*252+x]=v*0x01010101u;
   }
  }
 }
 munmap(pix,12*size);wl_shm_pool_destroy(pool);close(fd);ready=1;
 for(int j=0;j<12;j++)setup(&outs[j]);
 for(;;){
   if(hover && frame<12){
    paint(hover,frames[frame++]);wl_display_flush(display);
    struct pollfd f={wl_display_get_fd(display),POLLIN,0};
    if(poll(&f,1,19)==0)continue;
   }
   if(wl_display_dispatch(display)<0)break;
 }
 return 0;
}
