import os, json, subprocess, textwrap, sys

job = json.loads(os.environ['JOB_JSON'])
scenes = [str(x).strip() for x in job.get('scenes', []) if str(x).strip()]
if not scenes: raise SystemExit('Tidak ada scene')
scenes = scenes[:6]
out = '/tmp/anum_reel.mp4'
font = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
font_bold = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
filters=[]
for i, scene in enumerate(scenes):
    start=i*4; end=(i+1)*4
    safe=scene.replace('\\','\\\\').replace(':','\\:').replace("'", "\\'").replace('%','\\%').replace(',','\\,')
    filters.append(f"drawbox=x=65:y=h*0.58:w=iw-130:h=250:color=black@0.22:t=fill:enable='between(t,{start},{end})'")
    filters.append(f"drawtext=fontfile={font_bold}:text='{safe}':fontcolor=white:fontsize=58:line_spacing=18:borderw=3:bordercolor=black@0.55:shadowcolor=black@0.5:shadowx=2:shadowy=3:x=(w-text_w)/2:y=h*0.66-text_h/2:enable='between(t,{start},{end})'")
filters.append("drawtext=fontfile="+font+":text='ANUM CREATIVA':fontcolor=white@0.8:fontsize=26:x=(w-text_w)/2:y=h-105")
cmd=['ffmpeg','-y','-f','lavfi','-i',f"color=c=#18382f:s=1080x1920:r=25:d={len(scenes)*4}",'-vf',"noise=alls=7:allf=t+u,eq=brightness='0.018*sin(2*PI*t/9)',"+','.join(filters),'-c:v','libx264','-preset','veryfast','-crf','24','-pix_fmt','yuv420p','-movflags','+faststart','-an',out]
subprocess.run(cmd,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
with open(out,'rb') as f: import base64; encoded=base64.b64encode(f.read()).decode('ascii')
callback={'action':'render_complete','token':os.environ['CALLBACK_TOKEN'],'contentId':job['contentId'],'videoBase64':encoded}
import urllib.request
req=urllib.request.Request(job['callbackUrl'],data=json.dumps(callback).encode(),headers={'Content-Type':'application/json'},method='POST')
try:
    with urllib.request.urlopen(req, timeout=120) as response:
        response_body = response.read().decode()
        print("CALLBACK_STATUS:", response.status)
        print("CALLBACK_URL:", response.geturl())
        print("CALLBACK_RESPONSE:", response_body)
        result = json.loads(response_body)

    if not result.get('ok'):
        raise SystemExit('Callback gagal: ' + str(result))

    print('MP4 berhasil dikirim ke Google Drive: ' + result.get('url', ''))

except urllib.error.HTTPError as e:
    print("CALLBACK_HTTP_ERROR:", e.code)
    print("CALLBACK_ERROR_URL:", e.geturl())
    print("CALLBACK_ERROR_RESPONSE:", e.read().decode(errors='replace')[:4000])
    raise
