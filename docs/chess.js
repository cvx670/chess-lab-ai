// Board indices run from a8 (0) to h1 (63).
const initial = "rnbqkbnrpppppppp................................PPPPPPPPRNBQKBNR";
const white = p => p !== "." && p === p.toUpperCase();
const same = (a,b) => a !== "." && b !== "." && white(a) === white(b);
const inside = (r,c) => r >= 0 && r < 8 && c >= 0 && c < 8;
const knight = [[-2,-1],[-2,1],[-1,-2],[-1,2],[1,-2],[1,2],[2,-1],[2,1]];
const straight = [[1,0],[-1,0],[0,1],[0,-1]];
const diagonal = [[1,1],[1,-1],[-1,1],[-1,-1]];
const king = [...straight,...diagonal];
function start() {
  return {b:[...initial], w:true, rights:15, ep:-1, half:0};
}
function attacked(s, square, byWhite) {
  const r = square >> 3, c = square % 8;
  const pawnRow = r + (byWhite ? 1 : -1);
  for (const dc of [-1,1]) {
    if (inside(pawnRow,c+dc) && s.b[pawnRow*8+c+dc] === (byWhite?"P":"p")) return true;
  }
  for (const [dr,dc] of knight) {
    const y=r+dr,x=c+dc;
    if (inside(y,x) && s.b[y*8+x] === (byWhite?"N":"n")) return true;
  }
  for (let d=0;d<king.length;d++) {
    const [dr,dc]=king[d];
    for (let n=1;n<8;n++) {
      const y=r+dr*n,x=c+dc*n;
      if (!inside(y,x)) break;
      const p=s.b[y*8+x];
      if (p === ".") continue;
      if (white(p) === byWhite) {
        const t=p.toLowerCase();
        if (t==="q" || (n===1 && t==="k") || (d<4 && t==="r") || (d>=4 && t==="b")) return true;
      }
      break;
    }
  }
  return false;
}
function apply(s,m) {
  const b=s.b.slice(), p=b[m.f], captured=b[m.t];
  b[m.f]=".";
  if (m.ep) b[m.t+(s.w?8:-8)]=".";
  if (m.castle) {
    const rf=m.t>m.f?m.f+3:m.f-4, rt=(m.f+m.t)/2;
    b[rt]=b[rf]; b[rf]=".";
  }
  b[m.t]=m.p || p;
  let rights=s.rights;
  if (p==="K") rights &= ~3;
  if (p==="k") rights &= ~12;
  for (const [sq,bit] of [[63,1],[56,2],[7,4],[0,8]]) {
    if (m.f===sq || m.t===sq) rights &= ~bit;
  }
  return {b,w:!s.w,rights,ep:p.toLowerCase()==="p" && Math.abs(m.t-m.f)===16?(m.f+m.t)/2:-1,
    half:p.toLowerCase()==="p" || captured!=="." || m.ep ? 0 : s.half+1};
}
function pseudo(s) {
  const out=[];
  function add(f,t,extra={}) {
    if (s.b[f].toLowerCase()==="p" && (t<8 || t>=56)) {
      for (const p of (s.w?"QRBN":"qrbn")) out.push({f,t,...extra,p});
    } else out.push({f,t,...extra});
  }
  for (let f=0;f<64;f++) {
    const p=s.b[f];
    if (p==="." || white(p)!==s.w) continue;
    const r=f>>3,c=f%8,t=p.toLowerCase();
    if (t==="p") {
      const dr=s.w?-1:1, y=r+dr;
      if (!inside(y,c)) continue;
      if (s.b[y*8+c]===".") {
        add(f,y*8+c);
        if (r===(s.w?6:1) && s.b[(r+2*dr)*8+c]===".") add(f,(r+2*dr)*8+c);
      }
      for (const dc of [-1,1]) if (inside(y,c+dc)) {
        const dest=y*8+c+dc, q=s.b[dest];
        if (q!=="." && !same(p,q) && q.toLowerCase()!=="k") add(f,dest);
        else if (dest===s.ep) add(f,dest,{ep:true});
      }
      continue;
    }
    const dirs=t==="n"?knight:t==="b"?diagonal:t==="r"?straight:king;
    const limit=(t==="n" || t==="k")?1:7;
    for (const [dr,dc] of dirs) for (let n=1;n<=limit;n++) {
      const y=r+dr*n,x=c+dc*n;
      if (!inside(y,x)) break;
      const dest=y*8+x,q=s.b[dest];
      if (same(p,q) || q.toLowerCase()==="k") break;
      add(f,dest);
      if (q!==".") break;
    }
    if (t==="k") {
      const base=s.w?56:0, bit=s.w?1:4, rook=s.w?"R":"r";
      if (f===base+4 && !attacked(s,f,!s.w)) {
        if ((s.rights&bit) && s.b[base+7]===rook && s.b[base+5]==="." && s.b[base+6]==="."
          && !attacked(s,base+5,!s.w) && !attacked(s,base+6,!s.w)) add(f,base+6,{castle:true});
        if ((s.rights&(bit<<1)) && s.b[base]===rook && [1,2,3].every(i=>s.b[base+i]===".")
          && !attacked(s,base+3,!s.w) && !attacked(s,base+2,!s.w)) add(f,base+2,{castle:true});
      }
    }
  }
  return out;
}
function legal(s) {
  return pseudo(s).filter(m=>{
    const next=apply(s,m), k=next.b.indexOf(s.w?"K":"k");
    return k>=0 && !attacked(next,k,!s.w);
  });
}
const layers={P:0,N:1,B:2,R:3,Q:4,K:5,p:6,n:7,b:8,r:9,q:10,k:11};
let model=null;
function evaluate(s) {
  const {weights,biases}=model;
  let a=biases[0].slice();
  function addRow(row) { for(let j=0;j<a.length;j++) a[j]+=weights[0][row][j]; }
  for(let i=0;i<64;i++) if(s.b[i]!==".") addRow(layers[s.b[i]]*64+i);
  if(s.w) addRow(768);
  a=a.map(v=>Math.max(0,v));
  for(let k=1;k<weights.length;k++) {
    const next=biases[k].slice();
    for(let i=0;i<a.length;i++) for(let j=0;j<next.length;j++) next[j]+=a[i]*weights[k][i][j];
    a=k===weights.length-1?next:next.map(v=>Math.max(0,v));
  }
  return a[0];
}
function search(s,depth,alpha,beta,ply) {
  const moves=legal(s);
  if (!moves.length) return attacked(s,s.b.indexOf(s.w?"K":"k"),!s.w)?(s.w?-100000+ply:100000-ply):0;
  if(s.half>=100) return 0;
  if(depth===0) return evaluate(s);
  let best=s.w?-Infinity:Infinity;
  for(const m of moves) {
    const v=search(apply(s,m),depth-1,alpha,beta,ply+1);
    if(s.w) {best=Math.max(best,v); alpha=Math.max(alpha,best);}
    else {best=Math.min(best,v); beta=Math.min(beta,best);}
    if(alpha>=beta) break;
  }
  return best;
}
function bestMove(s,depth) {
  let best=null, score=s.w?-Infinity:Infinity, alpha=-Infinity,beta=Infinity;
  for(const m of legal(s)) {
    const v=search(apply(s,m),depth-1,alpha,beta,1);
    if(s.w?v>score:v<score) {score=v;best=m;}
    if(s.w) alpha=Math.max(alpha,score); else beta=Math.min(beta,score);
  }
  return best;
}
const glyph={K:"♚",Q:"♛",R:"♜",B:"♝",N:"♞",P:"♟"};
const boardEl=document.getElementById("board"), statusEl=document.getElementById("status");
const undoEl=document.getElementById("undo"), movesEl=document.getElementById("moves");
const squareName=i=>"abcdefgh"[i%8]+(8-(i>>3));
const key=s=>s.b.join("")+s.w+s.rights+s.ep;
let state=start(), selected=-1, history=[], busy=false, ready=false, token=0, last=null;
function insufficient(s) {
  const pieces=s.b.map((p,i)=>({p,i})).filter(({p})=>p!=="." && p.toLowerCase()!=="k");
  if(!pieces.length) return true;
  if(pieces.length===1 && "bn".includes(pieces[0].p.toLowerCase())) return true;
  return pieces.every(({p})=>p.toLowerCase()==="b") &&
    new Set(pieces.map(({i})=>((i>>3)+i%8)%2)).size===1;
}
function result() {
  const moves=legal(state);
  if(!moves.length) return attacked(state,state.b.indexOf(state.w?"K":"k"),!state.w)
    ? (state.w?"Black wins · checkmate":"White wins · checkmate") : "Draw · stalemate";
  if(state.half>=100) return "Draw · fifty-move rule";
  if(insufficient(state)) return "Draw · insufficient material";
  if(history.filter(h=>key(h.state)===key(state)).length>=2) return "Draw · repetition";
  return null;
}
function render() {
  const outcome=ready?result():null;
  const targets=selected>=0?legal(state).filter(m=>m.f===selected):[];
  boardEl.replaceChildren();
  for(let i=0;i<64;i++) {
    const button=document.createElement("button"), p=state.b[i];
    button.className="square "+(((i>>3)+i%8)%2?"dark":"light")+
      (i===selected?" selected":"")+(targets.some(m=>m.t===i)?" target":"")+
      (last && (i===last.f || i===last.t)?" last":"");
    button.setAttribute("aria-label",squareName(i)+(p==="."?" empty":" "+(white(p)?"white ":"black ")+p.toUpperCase()));
    if(p!==".") {
      const piece=document.createElement("span");
      piece.className=white(p)?"white":"black"; piece.textContent=glyph[p.toUpperCase()];
      button.append(piece);
    }
    if(i%8===0 || i>=56) {
      const coord=document.createElement("span");
      coord.className="coord "+(i%8===0?"rank":"file");
      coord.textContent=i%8===0?String(8-(i>>3)):"abcdefgh"[i%8];
      button.append(coord);
    }
    button.addEventListener("click",()=>clickSquare(i));
    boardEl.append(button);
  }
  statusEl.textContent=!ready?"Loading model…":outcome || (busy?"Bot is thinking…":
    (state.w?"White to move":"Black to move")+(attacked(state,state.b.indexOf(state.w?"K":"k"),!state.w)?" · check":""));
  undoEl.disabled=!history.length;
  movesEl.replaceChildren();
  for(let i=0;i<history.length;i+=2) {
    const li=document.createElement("li");
    li.textContent=history.slice(i,i+2).map(h=>h.label).join("  ·  ");
    movesEl.append(li);
  }
  movesEl.scrollTop=movesEl.scrollHeight;
}
function commit(m) {
  history.push({state,label:squareName(m.f)+"–"+squareName(m.t)+(m.p?"="+m.p.toUpperCase():"")});
  state=apply(state,m); last=m; selected=-1;
}
function clickSquare(i) {
  if(!ready || busy || !state.w || result()) return;
  const options=selected>=0?legal(state).filter(m=>m.f===selected && m.t===i):[];
  if(options.length) {
    let move=options[0];
    if(options.length>1) {
      const choice=window.prompt("Promote to Q, R, B or N","Q");
      if(choice===null) return;
      move=options.find(m=>m.p===choice.trim().toUpperCase());
      if(!move) return;
    }
    commit(move);
    if(result()) {render();return;}
    busy=true; render();
    const current=++token;
    setTimeout(()=>{
      if(current!==token) return;
      const reply=bestMove(state,Number(document.getElementById("depth").value));
      if(reply) commit(reply);
      busy=false; render();
    },30);
  } else {
    selected=state.b[i]!=="." && white(state.b[i])?i:-1;
    render();
  }
}
undoEl.addEventListener("click",()=>{
  ++token; busy=false; selected=-1;
  if(history.length) state=history.pop().state;
  if(!state.w && history.length) state=history.pop().state;
  last=null;render();
});
document.getElementById("reset").addEventListener("click",()=>{
  ++token;state=start();history=[];selected=-1;busy=false;last=null;render();
});
render();
fetch("model.json").then(r=>{if(!r.ok) throw new Error("Model unavailable");return r.json();})
  .then(m=>{model=m;ready=true;render();})
  .catch(()=>{statusEl.textContent="Could not load the model. Serve this folder over HTTP.";});
