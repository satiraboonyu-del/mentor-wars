const preloadedHeart35=new Set()
function preloadHeart35(a){if(!Number.isInteger(a)||preloadedHeart35.has(a))return;preloadedHeart35.add(a);for(let k=0;k<4;k++){const img=new Image();img.src='/art35/r'+a+'-'+k+'.webp'}preloadFight35(a)}
const fightSrc35=(a,k)=>'/art35/f'+a+'-'+k+'.webp'
function preloadFight35(a){for(let k=0;k<6;k++){const img=new Image();img.src=fightSrc35(a,k)}}
function heartHD35(a,k){
 const actor=k%3
 let src=null
 if(a===1&&k<6)src='/art35/r'+actor+'-'+Math.floor(k/3)+'.webp'
 if(a===4&&k<3)src='/art35/r'+actor+'-2.webp'
 if(a===7&&k>=3&&k<6)src='/art35/r'+actor+'-3.webp'
 if(a===2&&k<6)src=fightSrc35(actor,Math.floor(k/3))
 if(!src)return null
 return '<div class="picture66 hdHeart35" data-dante84="false" style="aspect-ratio:1"><img alt="" class="sheet66" src="'+src+'" style="width:100%;height:100%;left:0;top:0;object-fit:cover"></div>'
}
