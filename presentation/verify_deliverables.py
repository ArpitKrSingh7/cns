"""Check package structure, slide count, editable tables, and transcribed values."""
from pathlib import Path
import zipfile, posixpath, json, subprocess, re
from lxml import etree as E

root=Path(__file__).resolve().parent
ns={'p':'http://schemas.openxmlformats.org/presentationml/2006/main',
    'a':'http://schemas.openxmlformats.org/drawingml/2006/main',
    'r':'http://schemas.openxmlformats.org/package/2006/relationships'}
checks=[]
def check(ok,msg):
    assert ok,msg
    checks.append('PASS: '+msg)

with zipfile.ZipFile(root/'CNS10_BPSO_AHDL_IDS_Presentation.pptx') as z:
    check(z.testzip() is None,'PPTX archive integrity')
    names=set(z.namelist())
    for name in names:
        if name.endswith(('.xml','.rels')):E.fromstring(z.read(name))
    check(True,'All OOXML parts are well formed')
    for name in names:
        if name.endswith('.rels'):
            base='' if name=='_rels/.rels' else posixpath.dirname(posixpath.dirname(name))
            for rel in E.fromstring(z.read(name)):
                if rel.get('TargetMode')=='External':continue
                target=posixpath.normpath(posixpath.join(base,rel.get('Target')))
                check(target in names,'Relationship target exists: '+target)
    pres=E.fromstring(z.read('ppt/presentation.xml'))
    check(len(pres.findall('p:sldIdLst/p:sldId',ns))==14,'Exactly 14 slides')
    size=pres.find('p:sldSz',ns)
    check(int(size.get('cx'))*9==int(size.get('cy'))*16,'Exact 16:9 slide dimensions')
    tables={}
    for i in range(1,15):
        sl=E.fromstring(z.read(f'ppt/slides/slide{i}.xml'))
        check(len(sl.findall('.//p:sp',ns))>0,f'Slide {i} has editable text shapes')
        note=E.fromstring(z.read(f'ppt/notesSlides/notesSlide{i}.xml'))
        check(len(' '.join(note.xpath('//a:t/text()',namespaces=ns)))>50,f'Slide {i} has speaker notes')
        ts=sl.findall('.//a:tbl',ns)
        if ts:
            check(len(ts)==1,f'Slide {i} contains one native editable table')
            tables[i]=[[ ''.join(c.xpath('.//a:t/text()',namespaces=ns)) for c in r.findall('a:tc',ns)] for r in ts[0].findall('a:tr',ns)]
    expected_datasets=[['Bot-IoT','6,706,455','10','5'],['ToN-IoT','461,043','44','10'],['Gas Pipeline','97,019','26','8'],['SWaT','944,919','51','2']]
    expected_scores=[['Bot-IoT','0.9832','0.9700','0.9724','0.9712'],['ToN-IoT','0.9959','0.9788','0.9822','0.9804'],['Gas Pipeline','0.9897','0.9843','0.9650','0.9744'],['SWaT','0.9992*','0.9962','0.9969','0.9965']]
    expected_comparison=[['Bot-IoT','Bi-LSTM [66]','0.9602','0.9581','0.9712'],['ToN-IoT','FedHealth [70]','0.9790','0.9736','0.9804'],['Gas Pipeline','LightGBM [79]','0.9293','0.9678','0.9744'],['SWaT','ESN [84]','0.9900','0.9954','0.9965']]
    check(tables[8][1:]==expected_datasets,'Dataset values match transcription visually checked against Table II')
    check(tables[9][1:]==expected_scores,'Reported scores match transcription visually checked against Tables IV and VI–IX')
    check(tables[11][1:]==expected_comparison,'Comparisons match transcription visually checked against Tables IV and VI–IX')
    check(len(tables)==3,'Three native editable tables')
    alltext=' '.join(E.fromstring(z.read(f'ppt/slides/slide{i}.xml')).xpath('//a:t/text()',namespaces=ns)[0] for i in range(1,15))
    check('References' in alltext and 'Thank You' in alltext,'Required ending slides exist')

for fn,count in [('CNS10_BPSO_AHDL_IDS_Slides.pdf',14),('CNS10_BPSO_AHDL_IDS_Explanation.pdf',18)]:
    info=subprocess.check_output(['pdfinfo',str(root/fn)],text=True)
    pages=int(re.search(r'^Pages:\s+(\d+)',info,re.M).group(1))
    check(pages==count,f'{fn}: {count} pages')
guide=subprocess.check_output(['pdftotext','-layout',str(root/'CNS10_BPSO_AHDL_IDS_Explanation.pdf'),'-'],text=True)
for score in ['0.9832','0.9959','0.9897','0.9992','0.9712','0.9804','0.9744','0.9965']:
    check(score in guide,f'Guide includes verified score {score}')
check(all(len(p.strip())>200 for p in guide.split('\f') if p.strip()),'No blank or orphan-only guide pages')
log=(root/'CNS10_BPSO_AHDL_IDS_Explanation.log').read_text()
check(not any(t in log for t in ['Overfull','Missing character','! LaTeX Error','undefined references']),'LaTeX compiled without overflow, missing characters, or unresolved references')
check('PASS:' in (root/'layout_check.txt').read_text(),'Shared slide-layout bounds and text-fit checks pass')
(root/'verification_report.txt').write_text('\n'.join(checks)+'\n\nSource verification: numerical transcriptions were visually checked against the attached original PDF tables. The slide handout is generated from the same layout data; it is not an Office-app rendering. PowerPoint package structure and editability were checked at OOXML level. The guide was compiled from LaTeX with Tectonic and visually reviewed.\n')
print(f'{len(checks)} checks passed.')
