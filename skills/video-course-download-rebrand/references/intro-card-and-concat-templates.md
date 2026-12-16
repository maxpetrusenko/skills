# Brand intro card + concat templates

Copy-reproduce code for `video-course-download-rebrand`. PIL is available; numpy is NOT in the Hermes execute_code sandbox.

## Brand card PNG (PIL)

```python
from PIL import Image, ImageDraw, ImageFont
# black-on-white logo -> white-on-transparent
L = Image.open(LOGO_SRC).convert("L"); w,h = L.size
alpha = L.point(lambda x: 255 - x)
logo = Image.new("RGBA", (w,h), (255,255,255,0)); logo.putalpha(alpha)

def build_intro(module_name, lesson_title, out_png, W=1928, H=1080):
    bg=(13,14,16); amber=(254,199,111); ink=(240,240,240); muted=(150,150,150)  # brand tokens
    canvas=Image.new("RGBA",(W,H),bg); d=ImageDraw.Draw(canvas)
    lw=340; lh=int(logo.size[1]*lw/logo.size[0]); logo_r=logo.resize((lw,lh),Image.LANCZOS)
    lx=(W-lw)//2; ly=150; canvas.alpha_composite(logo_r,(lx,ly)); lyb=ly+lh
    fw=ImageFont.truetype("/System/Library/Fonts/HelveticaNeue.ttc",112)
    d.text((W//2,lyb+70),"TANTRA",font=fw,fill=ink,anchor="mm")
    d.text((W//2,lyb+190),"STUDIO",font=fw,fill=amber,anchor="mm")
    d.line([(W//2-140,lyb+250),(W//2+140,lyb+250)],fill=amber,width=2)
    fm=ImageFont.truetype("/System/Library/Fonts/HelveticaNeue.ttc",44)
    d.text((W//2,lyb+320),module_name.upper(),font=fm,fill=muted,anchor="mm")
    fl=ImageFont.truetype("/System/Library/Fonts/HelveticaNeue.ttc",58)
    d.text((W//2,lyb+408),lesson_title,font=fl,fill=ink,anchor="mm")
    canvas.convert("RGB").save(out_png)
```
Tune the `lyb+<dy>` offsets so the lesson title lands in the ~upper-80% of the frame; if it clips the bottom, shift the whole group UP (lower ly), not down.

## Probe source params

```python
ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,profile,level,width,height,pix_fmt,r_frame_rate,sample_aspect_ratio -of json SRC
ffprobe -v error -select_streams a:0 -show_entries stream=sample_rate,channels -of json SRC
```

## Render intro to a matched clip

```bash
ffmpeg -hide_banner -loglevel error -loop 1 -i card.png \
  -f lavfi -i anullsrc=r=<AR>:cl=<CH> -t 3.5 \
  -vf "fade=t=in:st=0:d=0.5,scale=<W>:<H>,format=yuv420p,setsar=<SAR>" \
  -r <fps> -c:v libx264 -profile:v main -level:v 4.2 -crf 19 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -ar <AR> -ac <CH> -shortest intro.mp4
```

## Concat (MUST re-encode; CUT = intro seconds to trim)

```bash
ffmpeg -hide_banner -loglevel error -i intro.mp4 -i SRC -filter_complex \
"[0:v]setpts=PTS-STARTPTS,fps=<FPS>,setsar=<SAR>[v0];[0:a]asetpts=PTS-STARTPTS[a0];\
[1:v]trim=start=<CUT>,setpts=PTS-STARTPTS,fps=<FPS>,setsar=<SAR>[v1];[1:a]atrim=start=<CUT>,asetpts=PTS-STARTPTS[a1];\
[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]" \
-map "[v]" -map "[a]" -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p \
-c:a aac -b:a 192k -r <FPS> -y OUT.mp4
```

## Validate output

```bash
# duration must equal 3.5 + (source_duration - CUT) within ~1s
ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 OUT.mp4
```

## Count on the 4TB / remote (avoid zsh glob)

```bash
# the mini's zsh globs '*.mp4' inside ssh one-liners -> use -type f with no name pattern
ssh maxiclaw 'find /Volumes/4TB/DEST -type f -name "*.mp4" | wc -l'
ssh maxiclaw 'du -sh /Volumes/4TB/DEST'
```
