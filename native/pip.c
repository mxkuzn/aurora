// cc -O2 -Wall -o pip pip.c -ljson-c
#define _GNU_SOURCE
#include <json-c/json.h>
#include <locale.h>
#include <poll.h>
#include <regex.h>
#include <signal.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/un.h>
#include <time.h>
#include <unistd.h>
#include <sys/inotify.h>
#include <sys/stat.h>
#include <fcntl.h>
#include <limits.h>
#include <errno.h>

typedef json_object J;
#define get json_object_object_get
#define num(o,k) json_object_get_int64(get(o,k))
#define flag(o,k) json_object_get_boolean(get(o,k))
#define each(o,i) for(size_t i=0;i<json_object_array_length(o);i++)
#define at json_object_array_get_idx
static J *spaces, *videos;
static regex_t title;
static bool overview;
static long due, target, save_due, gap_due, update_due;
static J *tiled, *games;
static bool steam;
static long steam_due, reconnect_due;
static J *disconnected;
static bool initial=true, adaptive=false;
static int shots, updates, opts;
static char script[PATH_MAX], config[PATH_MAX];
static char pin[128];
static void settings(void){
    J *cfg=json_object_from_file(config);
    const char *o=json_object_get_string(get(cfg,"pin"));
    snprintf(pin,sizeof pin,"%s",o?o:"");
    steam=flag(cfg,"steam");
    adaptive=flag(cfg,"gaps") && (!get(cfg,"mode") || !strcmp(json_object_get_string(get(cfg,"mode")),"normal"));
    json_object_put(cfg);
}
static void launch(const char *action,const char *arg) {
    if(access(script,R_OK)!=0)return;
    pid_t pid=fork();
    if(pid==0){
        signal(SIGCHLD,SIG_DFL);
        signal(SIGPIPE,SIG_DFL);
        execl("/usr/bin/systemd-run","systemd-run","--user","--quiet","--collect","--no-block","/usr/bin/python",script,action,arg,NULL);
        _exit(1);
    }
}

static int connect_niri(void) {
    const char *path = getenv("NIRI_SOCKET");
    struct sockaddr_un a={.sun_family=AF_UNIX};
    if (!path || strlen(path)>=sizeof(a.sun_path)) exit(1);
    strcpy(a.sun_path,path);
    int fd=socket(AF_UNIX,SOCK_STREAM|SOCK_CLOEXEC,0);
    if(fd<0 || connect(fd,(void*)&a,sizeof a)<0) { perror("Niri IPC"); exit(1); }
    return fd;
}

static void move(long id,long ws) {
    int fd=connect_niri();
    if(ws)
        dprintf(fd,"{\"Action\":{\"MoveWindowToWorkspace\":{\"window_id\":%ld,\"reference\":{\"Id\":%ld},\"focus\":false}}}\n",id,ws);
    else
        dprintf(fd,"{\"Action\":{\"MoveWindowToFloating\":{\"id\":%ld}}}\n",id);
    shutdown(fd,SHUT_WR);
    struct pollfd p={fd,POLLIN,0};
    char buf[256]={0};
    if(poll(&p,1,1000)<=0 || read(fd,buf,sizeof buf-1)<=0 || !strstr(buf,"\"Ok\""))
        fprintf(stderr,"Niri did not confirm PiP action\n");
    close(fd);
}

static long now(void){
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC,&t);
    return t.tv_sec*1000+t.tv_nsec/1000000;
}
static void files(int fd) {
    char buf[16384] __attribute__((aligned(__alignof__(struct inotify_event))));
    ssize_t n=read(fd,buf,sizeof buf);
    for(ssize_t p=0;p<n;){
        struct inotify_event *e=(void*)(buf+p);
        p+=sizeof(*e)+e->len;
        if(!e->len)continue;
        if(e->wd==shots && !(e->mask&IN_ISDIR) && strlen(e->name)>4 && !strcmp(e->name+strlen(e->name)-4,".png"))
            launch("shot",e->name);
        if(e->wd==updates && !strcmp(e->name,"db.lck")) update_due=now()+2500;
        if(e->wd==opts && !strcmp(e->name,"options.json")) settings();
    }
}
static J *lookup(long id) {
    if(spaces) each(spaces,i) if(num(at(spaces,i),"id")==id) return at(spaces,i);
    return NULL;
}
static void switch_to(long id) {
    if(adaptive)gap_due=now()+460;
    if(!json_object_object_length(videos)) return;
    if(pin[0]){
        J *dst=lookup(id);
        const char *out=json_object_get_string(get(dst,"output"));
        if(!out || strcmp(out,pin))return;
    }
    target=id;
    due=now()+100;
}
static void follow(void) {
    due=0;
    J *dst=lookup(target);
    if(!dst || !flag(dst,"is_active")) return;
    json_object_object_foreach(videos,key,w) {
        long src=json_object_get_int64(w);
        if(src && src!=target) move(atol(key),target);
    }
}
static void window(J *w) {
    const char *id=json_object_get_string(get(w,"id"));
    const char *name=json_object_get_string(get(w,"title"));
    if(!id) return;
    const char *app=json_object_get_string(get(w,"app_id"));
    if(app && !strncmp(app,"steam_app_",10) && app[10] && strspn(app+10,"0123456789")==strlen(app+10)){
        if(!get(games,id)){
            json_object_object_add(games,id,json_object_new_boolean(1));
            if(steam)steam_due=now()+600;
        }
    }
    long ws=flag(w,"is_floating")?0:num(w,"workspace_id");
    if(json_object_get_int64(get(tiled,id))!=ws){
        if(ws)json_object_object_add(tiled,id,json_object_new_int64(ws));
        else json_object_object_del(tiled,id);
        if(adaptive)gap_due=now()+460;
    }
    if(!name || regexec(&title,name,0,NULL,0)) {
        json_object_object_del(videos,id);
        return;
    }
    if(!get(videos,id)){
        if(!flag(w,"is_floating"))move(num(w,"id"),0);
        if(!initial)launch("pip-restore",id);
        save_due=now()+1500;
    }
    json_object_object_add(videos,id,json_object_new_int64(num(w,"workspace_id")));
}

static bool has_output(J *ws,const char *name){
 if(!ws||!name)return false;
 each(ws,i){
  const char *o=json_object_get_string(get(at(ws,i),"output"));
  if(o && !strcmp(o,name))return true;
 }
 return false;
}
static void remember_outputs(J *next){
 if(!spaces)return;
 each(spaces,i){
  J *w=at(spaces,i);
  const char *name=json_object_get_string(get(w,"output"));
  const char *id=json_object_get_string(get(w,"id"));
  if(name && id && get(w,"active_window_id") && !has_output(next,name))
    json_object_object_add(disconnected,id,json_object_new_string(name));
 }
 json_object_object_foreach(disconnected,k,out){
   if(k && has_output(next,json_object_get_string(out)))reconnect_due=now()+1200;
 }
}
static void restore_outputs(void){
 J *todo=json_object_new_object();
 json_object_object_foreach(disconnected,k,out){
  if(has_output(spaces,json_object_get_string(out))){
   J *w=lookup(atol(k));
   if(w && !json_object_equal(out,get(w,"output")) && get(w,"active_window_id"))
      json_object_object_add(todo,k,json_object_get(out));
   json_object_object_del(disconnected,k);
  }
 }
 if(json_object_object_length(todo))launch("orbit-reconnect",json_object_to_json_string(todo));
 json_object_put(todo);
}
static void event(J *e) {
    J *v;
    if((v=get(e,"WorkspacesChanged"))) {
        J *next=get(v,"workspaces");
        if(!next) return;
        remember_outputs(next);
        each(next,i) {
            J *w=at(next,i), *old=lookup(num(w,"id"));
            if(spaces && flag(w,"is_focused") && (!old || !flag(old,"is_active")))
                switch_to(num(w,"id"));
        }
        json_object_put(spaces);
        spaces=json_object_get(next);
    } else if((v=get(e,"WorkspaceActivated"))) {
        long id=num(v,"id");
        J *dst=lookup(id);
        // Focusing an already visible workspace on a second monitor is not a switch.
        if(!dst || flag(dst,"is_active")) return;
        each(spaces,i) {
            J *w=at(spaces,i);
            if(json_object_equal(get(w,"output"),get(dst,"output")))
                json_object_object_add(w,"is_active",json_object_new_boolean(w==dst));
        }
        if(flag(v,"focused")) switch_to(id);
    } else if((v=get(e,"WindowsChanged"))) {
        json_object_put(tiled);tiled=json_object_new_object();
        json_object_put(videos);
        videos=json_object_new_object();
        J *wins=get(v,"windows");
        if(wins) each(wins,i) window(at(wins,i));
        initial=false;
    } else if((v=get(e,"WindowLayoutsChanged"))) {
        J *c=get(v,"changes");
        if(c && json_object_object_length(videos)) each(c,i){
            const char *key=json_object_get_string(at(at(c,i),0));
            if(key && get(videos,key))save_due=now()+900;
        }
    } else if((v=get(e,"WindowOpenedOrChanged"))) {
        window(get(v,"window"));
    } else if((v=get(e,"WindowClosed"))) {
        const char *key=json_object_get_string(get(v,"id"));
        if(get(games,key)){
            json_object_object_del(games,key);
            if(steam)steam_due=now()+3000;
        }
        if(adaptive && get(tiled,key))gap_due=now()+460;
        json_object_object_del(tiled,key);
        json_object_object_del(videos,key);
    } else if((v=get(e,"OverviewOpenedOrClosed"))) {
        overview=flag(v,"is_open");
        if(!overview && due) due=now()+100;
    }
}

int main(void) {
    setlocale(LC_CTYPE,"");
    if(regcomp(&title,"^(picture[- ]in[- ]picture)$",REG_EXTENDED|REG_ICASE|REG_NOSUB)) return 1;
    signal(SIGPIPE,SIG_IGN);
    signal(SIGCHLD,SIG_IGN);
    const char *home=getenv("HOME");
    char dir[PATH_MAX];
    snprintf(dir,sizeof dir,"%s/Pictures/Screenshots",home);
    snprintf(script,sizeof script,"%s/.local/share/aurora-local/studio.py",home);
    snprintf(config,sizeof config,"%s/.local/share/aurora-local/options.json",home);
    int in=inotify_init1(IN_CLOEXEC|IN_NONBLOCK);
    shots=inotify_add_watch(in,dir,IN_CLOSE_WRITE|IN_MOVED_TO);
    updates=inotify_add_watch(in,"/var/lib/pacman",IN_DELETE);
    snprintf(dir,sizeof dir,"%s/.local/share/aurora-local",home);
    opts=inotify_add_watch(in,dir,IN_MOVED_TO|IN_CLOSE_WRITE);
    settings();
    disconnected=json_object_new_object();
    games=json_object_new_object();
    tiled=json_object_new_object();
    videos=json_object_new_object();
    int fd=connect_niri();
    dprintf(fd,"\"EventStream\"\n");
    shutdown(fd,SHUT_WR);
    struct pollfd p[]={{fd,POLLIN,0},{in,POLLIN,0}};
    struct json_tokener *tok=json_tokener_new();
    for(;;) {
        long wait=-1;
        if(!overview && due) {
            wait=due-now();
            if(wait<=0) { follow(); continue; }
        }
        long t=now();
        if(save_due && t>=save_due){
            save_due=0;
            if(json_object_object_length(videos))launch("pip-save",NULL);
        }
        if(gap_due && t>=gap_due){
            gap_due=0;
            if(adaptive)launch("spacing",NULL);
        }
        if(update_due && t>=update_due){update_due=0;launch("check-update",NULL);}
        if(steam_due && t>=steam_due){steam_due=0;if(steam)launch("steam-state",NULL);}
        if(reconnect_due && t>=reconnect_due){reconnect_due=0;restore_outputs();}
        long timers[]={save_due,gap_due,update_due,steam_due,reconnect_due};
        for(int i=0;i<5;i++)if(timers[i] && (wait<0 || timers[i]-t<wait))wait=timers[i]-t;
        int r=poll(p,2,wait);
        if(r<0 && errno==EINTR)continue;
        if(r<0) return 1;
        if(!r) continue;
        if(p[1].revents&POLLIN)files(in);
        if(!p[0].revents)continue;
        char buf[16384];
        ssize_t n=read(fd,buf,sizeof buf);
        if(n<=0) return 1;
        for(size_t pos=0;pos<(size_t)n;) {
            J *e=json_tokener_parse_ex(tok,buf+pos,n-pos);
            pos+=json_tokener_get_parse_end(tok);
            if(e) { event(e); json_object_put(e); }
            else if(json_tokener_get_error(tok)!=json_tokener_continue) return 1;
        }
    }
}
