import re
from pathlib import Path
def demo(doc):
    def sub(a,b):
        nonlocal doc
        if a not in doc: raise ValueError(a[:50])
        doc=doc.replace(a,b)
    sub('V3.4 • MULTIPLAYER','DEMO • M01–03')
    sub('SEASON 01　 /　 STAR AUCTION','DEMO　 /　 MISSION 01–03')
    sub('รับรหัสเล่นออนไลน์ทาง LINE','สนับสนุนผู้พัฒนาผ่าน LINE')
    sub("if(k==='final'&&!net)h+=", "if(false)h+=")
    doc=re.sub(r" if\(false\)h\+='<button [^\n]*Zero50.after[^\n]*\n if\(k==='final'&&net\)h\+=[^\n]*", " if(k==='final')h=demoThanks(h)",doc)
    assert 'pause27(3,Zero50.after)' not in doc
    sub('function summary37(final){', Path(__file__).with_name('thanks.js').read_text()+'\nfunction summary37(final){')
    sub('function child34(doc,i){',"""function child34(doc,i){
 if(i===1)doc=doc.replace('CFG.studio||studioAsset', "'/studio-demo.webp'").replace('</head>','<style>.cutPanel .studioOpening img{object-position:45% 52%;height:clamp(170px,30svh,330px)}.cutPanel .tutorialChoices img.portrait{width:min(100%,128px);height:auto;aspect-ratio:3/4;object-fit:cover}</style></head>')
 """)
    doc=re.sub('<footer [^>]*><button [^>]*developer=1[^>]*>ผู้พัฒนา</button></footer>','',doc)
    doc=re.sub('<label [^>]*>นำเข้าเซฟ <input [^>]*></label>','',doc)
    return doc
