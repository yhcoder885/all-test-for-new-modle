"""测试姿态、顶点接触和路线。固定房间与车座，跳过渲染和灯光，默认平地，不会访问网络。"""
import argparse
import json
import math
import runpy
import subprocess
from pathlib import Path
src=Path(__file__).resolve().parent
kit=src/"actors_tools"

def fixture():
    base=(src/"base.in").read_text()
    game=runpy.run_path(str(src/"actors.py"))["apply"](base)
    def slice_of(left,right):
        i=game.index(left)
        return game[i:game.index(right,i+len(left))]
    three=(src.parent/"assets"/"three.min.js").read_text()
    yield "!"+three+"""
const THREE=module.exports,innerWidth=600,innerHeight=390,onCPU=false;
THREE.TextureLoader.prototype.load=()=>new THREE.Texture();
"""
    yield slice_of("const T = THREE","function createRenderer(")
    yield "const cam=new T.PerspectiveCamera(52,1.52,.045,420),scene=new T.Scene();"
    for a,b in [
        ("const group = (parent","// 将静态小屋"),
        ("const B = (g,", "function canvas("),
        ("let dots =", "// 为积雪画"),
        ("function bead(g,", "function catenary"),
        ("function frame(pos", "function orbitView"),
    ]:
        yield slice_of(a,b)
    yield """
const townHouses=[{name:"CAFÉ",g:group(world,8,0,10.9),w:6.53}],windows3D=[],sky={},train={},cars=[group(world)],ratio=1,readyImages=[],imgLoader=new T.TextureLoader();
let mode='inspect',t=0,weatherBlend=.58;
cars[0].userData.riders=[{x:9,y:.401,z:-14,yaw:0}];
const glowNear={value:[]},nearestLight={value:[]},cafePower={value:1},texset={snow_02_diff:{value:null}};
function newTrack(){}
"""
    decorations=src/"foliageDecor.js"
    if decorations.exists() and (src/"materialsBevel.js").exists():
        js=decorations.read_text()
        yield (src/"materialsBevel.js").read_text()
        yield "const roundStock=chamferGeometry();"
        yield js[js.index("function wrappedFabric("):js.index("function wrappedParcel(")]
    yield slice_of("// 人物以盆骨", "// 隧道门廊")
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group()
    group.add_argument("--cost",action="store_true",help="测算人物和飞行队动态更新、缓冲区与提交预算")
    group.add_argument("--tack",action="store_true",help="逐顶点检查 40 秒内四头鹿的牵绳与体表间隔")
    group.add_argument("--indices",action="store_true",help="导出附件静态网格供重算远景索引")
    group.add_argument("--mirror",type=Path,metavar="samples.jsonl",help="重放 watch.py 的相机，比较镜湖反射的角色提交范围")
    group.add_argument("--relief",action="store_true",help="对照实际高程图，测量街道、广场与冰面的步态接触，需 Pillow")
    args=parser.parse_args()
    program="\n".join(fixture())
    if args.mirror:
        samples=[]
        for line in args.mirror.read_text().splitlines():
            data=json.loads(line)
            item={k:float(data[k]) for k in ["time","air","lens"]}
            for key,n in [("camera",3),("rotation",4),("size",2)]:
                r=data[key]
                if len(r)!=n or not all(math.isfinite(v) for v in r):
                    parser.error(f"无效相机字段 {key}")
                item[key]=list(map(float,r))
            if min(item["size"])<=0 or not 0<item["lens"]<180:
                parser.error("画幅或视场角无效")
            samples.append(item)
        if not samples:
            parser.error("样本文件为空")
        program+="\nconst castSampleList="+json.dumps(samples,allow_nan=False)+";\n"
        program+=(kit/"reflect_bench.js").read_text()
    elif args.relief:
        from PIL import Image
        import base64
        pic=Image.open(src.parent/'assets/light/relief.png').convert("RGBA")
        data=base64.b64encode(pic.tobytes()).decode()
        program+='\nconst terrainPixels=Buffer.from("'+data+'","base64"),terrainSize='+str(pic.width)+';\n'
        program+=(src/'coreShore.js').read_text().split("const shoreBody")[0]+'\n'
        program+='function surfaceAt'+(src/'coreTerrain.js').read_text().split("function surfaceAt")[1]+'\n'
        program+=(kit/'relief.js').read_text()
    elif args.indices:
        program+=(kit/"extract_lod.js").read_text()
    elif args.cost:
        program+=(kit/"allocation.js").read_text()
    elif args.tack:
        program+=(kit/"tack.js").read_text()
    else:
        program+=(kit/"verification.js").read_text()
    command=subprocess.run(["node","-"],text=True,input=program,capture_output=True,timeout=360 if args.relief else 180)
    if command.returncode:
        raise RuntimeError(command.stderr[-1400:])
    if args.indices:
        (kit/"source_shape.json").write_text(command.stdout)
    else:
        print(command.stdout.rstrip())
if __name__=="__main__":
    main()
