if(!window.fabric){document.getElementById('status').textContent='Fabric.js could not load. Check internet access.';}else{
const $=id=>document.getElementById(id), W=900,H=650;const c=new fabric.Canvas('board',{width:W,height:H,backgroundColor:'white',preserveObjectStacking:true});let mode='select',start=null,preview=null,history=[],pos=-1,busy=false,z=1;const key=window.BOARD_KEY||'sciencehub-test';
function paper(){const p=document.createElement('canvas');p.width=p.height=20;const x=p.getContext('2d');x.fillStyle='white';x.fillRect(0,0,20,20);x.strokeStyle='#dce5ed';x.beginPath();if($('paper').value!=='plain'){x.moveTo(0,0);x.lineTo(20,0);if($('paper').value==='grid'){x.moveTo(0,0);x.lineTo(0,20);}x.stroke();}c.setBackgroundColor(new fabric.Pattern({source:p,repeat:'repeat'}),c.renderAll.bind(c));}
function snapshot(){return JSON.stringify({objects:c.getObjects().map(o=>o.toObject()),paper:$('paper').value});}
function record(){if(busy)return;const s=snapshot();if(history[pos]===s)return;history=history.slice(0,pos+1);history.push(s);if(history.length>50)history.shift();pos=history.length-1;try{localStorage.setItem(key,s);}catch(e){$('status').textContent='Browser storage unavailable. Use Save JSON.';}}
function restore(s,done){busy=true;const d=JSON.parse(s);$('paper').value=d.paper||'grid';c.loadFromJSON({objects:d.objects},()=>{paper();busy=false;select(mode);c.requestRenderAll();if(done)done();});}
function select(m){mode=m;c.discardActiveObject();c.isDrawingMode=m==='pen'||m==='marker';c.selection=m==='select';c.forEachObject(o=>{o.selectable=m==='select';o.evented=m==='select'||m==='erase';});if(c.isDrawingMode){c.freeDrawingBrush=new fabric.PencilBrush(c);c.freeDrawingBrush.color=m==='marker'?$('color').value+'55':$('color').value;c.freeDrawingBrush.width=Number($('width').value)*(m==='marker'?5:1);}document.querySelectorAll('[data-mode]').forEach(b=>b.classList.toggle('active',b.dataset.mode===m));c.requestRenderAll();}
function shape(a,b){const x=Math.min(a.x,b.x),y=Math.min(a.y,b.y),w=Math.max(1,Math.abs(a.x-b.x)),h=Math.max(1,Math.abs(a.y-b.y)),s={stroke:$('color').value,strokeWidth:+$('width').value,fill:'transparent',selectable:false,evented:false};if(mode==='rect')return new fabric.Rect({...s,left:x,top:y,width:w,height:h});if(mode==='circle')return new fabric.Ellipse({...s,left:x,top:y,rx:w/2,ry:h/2});if(mode==='triangle')return new fabric.Triangle({...s,left:x,top:y,width:w,height:h});if(mode==='arrow'){const t=Math.atan2(b.y-a.y,b.x-a.x),l=14;return new fabric.Polyline([{x:a.x,y:a.y},{x:b.x,y:b.y},{x:b.x-l*Math.cos(t-.45),y:b.y-l*Math.sin(t-.45)},{x:b.x,y:b.y},{x:b.x-l*Math.cos(t+.45),y:b.y-l*Math.sin(t+.45)}],s);}return new fabric.Line([a.x,a.y,b.x,b.y],s);}
c.on('mouse:down',e=>{if(mode==='erase'){if(e.target){c.remove(e.target);record();}return;}if(['line','arrow','rect','circle','triangle'].includes(mode))start=c.getPointer(e.e);});c.on('mouse:move',e=>{if(!start)return;if(preview)c.remove(preview);preview=shape(start,c.getPointer(e.e));c.add(preview);c.requestRenderAll();});c.on('mouse:up',()=>{if(start){start=null;preview=null;record();}});c.on('path:created',record);c.on('object:modified',record);c.on('text:changed',record);
document.querySelectorAll('[data-mode]').forEach(b=>b.onclick=()=>select(b.dataset.mode));$('color').onchange=$('width').oninput=()=>select(mode);$('paper').onchange=()=>{paper();record();};$('text').onclick=()=>{select('select');const o=new fabric.IText('Text',{left:80,top:80,fontSize:24,fill:$('color').value});c.add(o);c.setActiveObject(o);o.enterEditing();o.selectAll();record();};$('undo').onclick=()=>{if(pos>0&&!busy)restore(history[--pos],()=>{try{localStorage.setItem(key,history[pos]);}catch(e){}});};$('redo').onclick=()=>{if(pos<history.length-1&&!busy)restore(history[++pos],()=>{try{localStorage.setItem(key,history[pos]);}catch(e){}});};$('clear').onclick=()=>{if(confirm('Clear the board?')){c.getObjects().slice().forEach(o=>c.remove(o));record();}};
// Insert images from clipboard or drag and drop
function insertImage(file) {
    if (!file || !file.type.startsWith('image/')) return;

    const reader = new FileReader();

    reader.onload = () => {
        fabric.Image.fromURL(reader.result, img => {
            if (!img || !img.width) return;

            select('select');

            const scale = Math.min(
                1,
                W * 0.75 / img.width,
                H * 0.75 / img.height
            );

            img.set({
                left: 40,
                top: 40,
                scaleX: scale,
                scaleY: scale,
                selectable: true,
                evented: true
            });

            c.add(img);
            c.setActiveObject(img);
            c.requestRenderAll();
            record();

            $('status').textContent = 'Image inserted';
        });
    };

    reader.readAsDataURL(file);
}

// Ctrl + V / Cmd + V
document.addEventListener('paste', event => {
    if (c.getActiveObject()?.isEditing) return;

    const items = event.clipboardData?.items || [];

    for (const item of items) {
        if (item.type.startsWith('image/')) {
            event.preventDefault();
            insertImage(item.getAsFile());
            break;
        }
    }
});

// Drag and drop
const dropArea = $('sheet');

dropArea.addEventListener('dragover', event => {
    event.preventDefault();
    event.dataTransfer.dropEffect = 'copy';
});

dropArea.addEventListener('drop', event => {
    event.preventDefault();

    for (const file of event.dataTransfer.files) {
        insertImage(file);
    }
});
function download(url,name){const a=document.createElement('a');a.href=url;a.download=name;a.click();}$('png').onclick=()=>{c.discardActiveObject();c.renderAll();download(c.toDataURL({format:'png'}),'whiteboard.png');};$('save').onclick=()=>{const u=URL.createObjectURL(new Blob([snapshot()],{type:'application/json'}));download(u,'whiteboard.json');setTimeout(()=>URL.revokeObjectURL(u),1000);};$('load').onchange=async e=>{try{const d=JSON.parse(await e.target.files[0].text());if(!Array.isArray(d.objects))throw Error();restore(JSON.stringify(d),record);}catch(err){alert('Invalid board file');}e.target.value='';};$('image').onchange=e=>{const f=e.target.files[0];if(!f)return;const r=new FileReader();r.onload=()=>fabric.Image.fromURL(r.result,o=>{select('select');o.scaleToWidth(Math.min(350,o.width));o.set({left:40,top:40});c.add(o);record();});r.readAsDataURL(f);e.target.value='';};function zoom(){const scale=Math.min(1,$('sheet').clientWidth/W)*z;c.setDimensions({width:W*scale,height:H*scale});c.setZoom(scale);$('zoom').textContent=Math.round(z*100)+'%';} $('plus').onclick=()=>{z=Math.min(3,z+.2);zoom();};$('minus').onclick=()=>{z=Math.max(.4,z-.2);zoom();};window.addEventListener('resize',zoom);$('full').onclick=()=>{if(document.fullscreenElement)document.exitFullscreen();else document.documentElement.requestFullscreen?.().catch(()=>{$('status').textContent='Fullscreen unavailable in this embed.';});};document.addEventListener('keydown',e=>{if(e.key==='Delete'&&mode==='select'&&!c.getActiveObject()?.isEditing){c.getActiveObjects().forEach(o=>c.remove(o));c.discardActiveObject();record();}});paper();select('select');zoom();try{const s=localStorage.getItem(key);if(s)restore(s,record);else record();}catch(e){record();}
}
