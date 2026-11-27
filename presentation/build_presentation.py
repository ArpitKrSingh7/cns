"""Build an editable OOXML PowerPoint and a matching PDF handout, offline.

Technical content is transcribed from the supplied IEEE PDF. Native PowerPoint
text, shapes and tables remain editable; the attributed paper diagram is a PNG.
"""
from pathlib import Path
from xml.sax.saxutils import escape
import json, zipfile, math, textwrap
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'CNS10_BPSO_AHDL_IDS_Presentation.pptx'
W, H = 960, 540  # points; exactly 16:9
BLUE, BLACK, GRAY, PALE, LINE = '15385E', '111111', '566374', 'F0F4F8', 'D4DDE6'
P = 'http://schemas.openxmlformats.org/presentationml/2006/main'
A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
NS = f'xmlns:a="{A}" xmlns:r="{R}" xmlns:p="{P}"'
FONT = Path('/usr/share/fonts/truetype/liberation2')
for name, fn in [('Arial','LiberationSans-Regular.ttf'),('Arial-Bold','LiberationSans-Bold.ttf'),('Arial-Italic','LiberationSans-Italic.ttf')]:
    pdfmetrics.registerFont(TTFont(name, str(FONT / fn)))

def emu(pt): return str(round(pt*12700))
def esc(s): return escape(str(s))
def wrap(s, width, size, bold=False):
    font='Arial-Bold' if bold else 'Arial'
    lines=[]
    for para in s.split('\n'):
        line=''
        for word in para.split():
            test=(line+' '+word).strip()
            if line and pdfmetrics.stringWidth(test,font,size)>width:
                lines.append(line);line=word
            else: line=test
        lines.append(line)
    return lines

slides=[]
class Slide:
    def __init__(self,title,source='',notes=''):
        self.title,self.source,self.notes=title,source,notes
        self.items=[];slides.append(self)
        self.text(title,44,28,870,45,31,BLUE,True)
        self.rect(44,84,872,1.3,BLUE)
        self.text('Team CNS10  |  CS6103',44,516,250,15,9,GRAY)
        if source:self.text(source,300,515,570,18,9,GRAY,align='right')
        self.text(f'{len(slides):02d} / 14',875,515,42,18,9,GRAY,align='right')
    def text(self,s,x,y,w,h,size=23,color=BLACK,bold=False,align='left',leading=1.13):
        self.items.append(dict(kind='text',text=s,x=x,y=y,w=w,h=h,size=size,color=color,bold=bold,align=align,leading=leading))
    def rect(self,x,y,w,h,color):self.items.append(dict(kind='rect',x=x,y=y,w=w,h=h,color=color))
    def bullets(self,entries,x=52,y=117,w=850,size=24,gap=17):
        for entry in entries:
            lines=wrap(entry,w-25,size);h=len(lines)*size*1.13+3
            self.text('•',x,y,16,size*1.25,size,BLUE)
            self.text(entry,x+25,y,w-25,h,size)
            y+=h+gap
        return y
    def sub(self,s,x,y,w=400):self.text(s,x,y,w,30,20,BLUE,True)
    def table(self,headers,rows,x,y,widths,rowh=43,size=20,highlights=()):
        self.items.append(dict(kind='table',headers=headers,rows=rows,x=x,y=y,w=sum(widths),h=rowh*(len(rows)+1),widths=widths,rowh=rowh,size=size,highlights=list(highlights)))
    def image(self,path,x,y,w,h):
        iw,ih=Image.open(ROOT/path).size
        ratio=min(w/iw,h/ih);dw,dh=iw*ratio,ih*ratio
        self.items.append(dict(kind='image',path=str(path),x=x+(w-dw)/2,y=y+(h-dh)/2,w=dw,h=dh))

s=Slide('BPSO-AHDL-IDS:', 'Lu et al., IEEE TASE, vol. 22, 2025',
'''Introduce the full title and six authors. This is a seminar about a published paper, not a reproduction of its experiments. The main idea is to let binary particle swarm optimization select a CNN–RNN hybrid model and its training settings. The paper is in IEEE Transactions on Automation Science and Engineering, volume 22, pages 15859–15877, 2025; DOI 10.1109/TASE.2025.3572510.''')
s.text('Binary Particle Swarm Optimization-Based Automated Hybrid\nDeep Learning Model for Intrusion Detection of Internet of Things',44,110,872,93,26,BLUE,True)
s.text('Kang-Di Lu, Yao-Wei Yang, Guo-Qiang Zeng, Chen Peng,\nGuang-Gang Geng, and Jian Weng',44,216,872,52,18)
s.text('IEEE Transactions on Automation Science and Engineering, vol. 22, pp. 15859–15877, 2025\nDOI: 10.1109/TASE.2025.3572510',44,277,872,44,14,GRAY)
s.rect(44,339,872,1,LINE)
s.text('Team CNS10',44,353,250,30,22,BLUE,True)
s.text('CS23I1019 — Abdur Rahim\nCS23I1022 — Arpit Kumar Singh\nCS23I1007 — GOSALA BUELA',44,394,420,79,18)
s.text('CS6103 — Computer and Network Security\nDepartment of Computer Science and Engineering\nIIITDM Kancheepuram',480,394,436,79,17)

s=Slide('Overview / Agenda','Paper: Sections I–VII',
'''Follow the paper from its security problem to its proposed automated design method, experimental evaluation, and stated future directions. The experimental setup also explains the search procedure, because there is no separate methodology slide in the requested fourteen-slide structure.''')
agenda=['Background','Research Gap','Motivation','Objectives','Experimental Setup','Datasets','Results','Discussion','Conclusion and Future Work']
for i,t in enumerate(agenda):
    col=0 if i<5 else 1;row=i if i<5 else i-5;x=60+col*455;y=121+row*72
    s.text(f'{i+1:02d}',x,y,42,32,20,GRAY)
    s.text(t,x+55,y,370,42,23)

s=Slide('Background','Paper: Sections I, III; Figs. 1–3',
'''IoT connects intelligent devices in settings such as healthcare, transport and power systems. Limited resources and unattended deployment expose devices to attacks. An intrusion detection system identifies malicious or abnormal activity. The authors describe weaker conventional ML performance as traffic features and attacks become more complex. CNNs extract features, whereas RNNs and their LSTM/GRU variants capture sequential dependencies. A hybrid aims to combine these strengths. The simple flow is an explanatory summary of Figs. 1–3, not a new experimental architecture.''')
s.bullets(['IoT devices exchange data across healthcare, transport, power systems, and other services.',
           'Limited device resources and unattended deployment create security vulnerabilities.',
           'An intrusion detection system (IDS) identifies attacks and abnormal activity.',
           'Deep learning learns features; combining CNN and RNN can improve detection.'],size=23,gap=14)
for x,w,title,detail in [(53,265,'CNN','Extracts input features'),(347,265,'RNN / LSTM / GRU','Learns sequence patterns'),(641,265,'IDS output','Identifies normal / attack')]:
    s.rect(x,397,w,80,PALE);s.text(title,x+12,410,w-24,26,20,BLUE,True,align='center');s.text(detail,x+12,445,w-24,22,15,align='center')
s.text('→',321,421,23,30,23,BLUE);s.text('→',615,421,23,30,23,BLUE)

s=Slide('Research Gap','Paper: Sections I, II-B, II-C',
'''The gap is joint automated design of the hybrid model. Existing hybrid IDSs often depend on manual trial and error to set convolution kernels, pooling, recurrent layers and training settings. The authors identify incomplete exploration of this large combination space and limited generalization to different IoT scenarios. Prior automated work mainly targets single models. An example related work uses an optimizer to tune hybrid hyperparameters, but the claimed gap is systematic joint optimization of hybrid architectures and hyperparameters.''')
s.bullets(['Hybrid models have many architecture choices and training hyper-parameters.',
           'Manual trial-and-error design requires time, computation, and domain expertise.',
           'Incomplete exploration can produce suboptimal models with limited generalization.',
           'Earlier automated deep learning mainly optimizes single models.',
           'Gap: jointly automate the architecture and hyper-parameters of hybrid IDS models.'],size=24,gap=15)

s=Slide('Motivation','Paper: Section I; Section V-A',
'''The authors want to retain the complementary strengths of convolutional and recurrent learning while reducing dependence on expert manual model design. The search is discrete, nondifferentiable and nonconvex. Binary PSO is a gradient-free population search and is well suited to binary-encoded choices. Automatic design can be repeated for a new dataset, but the paper still selects its BPSO population and generation limits through trial and error; automation is not the removal of every human choice.''')
s.bullets(['Use the complementary strengths of CNN and RNN for IoT intrusion detection.',
           'Reduce dependence on expert-led manual model design.',
           'Search a difficult, discrete model-design space using gradient-free BPSO.',
           'Apply the automated design process to datasets from different IoT scenarios.'],size=25,gap=22)
s.rect(52,426,856,57,PALE)
s.text('Core idea: automate the choice of the hybrid model and its training settings.',67,441,826,35,21,BLUE,True)

s=Slide('Objectives','Paper: contributions (Section I); Sections IV–V; Fig. 6',
'''The contributions are an automated hybrid IDS, a binary encoding for architecture and training settings, and evaluation on four datasets. The search encodes batch size, learning rate, optimizer, convolutional settings and recurrent settings. Fitness is the validation F1-score. Figure 6 is an illustrative search example from the paper: a bit pair changes from 10 to 01, selecting LSTM instead of GRU. It is not the final architecture for all four datasets. Other parts of the example are retained as printed in the source.''')
s.bullets(['Develop a BPSO-based IDS that automatically designs a CNN–RNN hybrid.',
           'Jointly encode and optimize training settings and neural architecture.',
           'Evaluate detection performance on four IoT / industrial datasets.'],x=52,y=120,w=315,size=22,gap=24)
s.text('Illustrative architecture update (Fig. 6)',386,117,529,31,20,BLUE,True)
s.image(Path('assets/paper_fig06_before.png'),399,159,216,227)
s.image(Path('assets/paper_fig06_after.png'),682,159,216,227)
s.text('→',625,245,49,51,38,BLUE,True,align='center')
s.text('GRU component',399,393,216,26,17,BLUE,True,align='center')
s.text('LSTM component',682,393,216,26,17,BLUE,True,align='center')
s.rect(386,429,529,56,PALE)
s.text('Search objective: maximize validation F1-score.',399,445,502,31,20,BLUE,True)

s=Slide('Experimental Setup','Paper: Sections IV, V, VI; Table III; Eqs. (17)–(27)',
'''Environment: four GTX 1080Ti GPUs; Python 3.8.10, PyTorch 1.8.2, NumPy 1.19.3, Pandas 1.3.1. Min–max normalization is used for Bot-IoT, ToN-IoT and SWaT; L2 normalization is used for Gas Pipeline. No explicit balancing technique is used. The paper identifies training, validation and test sets but does not give split percentages or a sampling strategy. Train weights with cross-entropy, evaluate each candidate on validation F1, update particle velocities and binary positions, and select the best model for final evaluation. Population N=20 and maximum generations=30 for the first three datasets; N=30 and generations=20 for SWaT. Search training epochs=30 and final training epochs=200. Table III: inertia upper/lower bounds=0.8/0.4; velocity upper/lower bounds=10/−10; c1=c2=1.5. These search-control choices are not themselves automatically optimized.''')
s.sub('Environment and preprocessing',52,110)
s.bullets(['4 × GTX 1080Ti GPUs; Python 3.8.10,\nPyTorch 1.8.2, NumPy 1.19.3, Pandas 1.3.1.',
           'Min–max: Bot-IoT, ToN-IoT, SWaT.\nL2 normalization: Gas Pipeline.',
           'Training / validation / test sets;\nsplit percentages are not specified.',
           'No explicit data-balancing method.'],x=52,y=154,w=427,size=19.5,gap=17)
s.sub('Training and optimization',507,110)
s.bullets(['Train weights with cross-entropy;\nuse validation F1-score as fitness.',
           'Population / generations: 20 / 30;\nSWaT uses 30 / 20.',
           '30 epochs during search;\n200 epochs for final training.',
           'Inertia: 0.8 → 0.4; velocity: −10 to 10;\nc1 = c2 = 1.5.'],x=507,y=154,w=409,size=19.5,gap=17)
s.text('Decode → train → validate → update particles → select the best model',52,435,864,27,20,BLUE,True)
s.text('Metrics: accuracy (ACC), precision (PRE), recall (REC), and F1-score.',52,475,864,26,18,BLUE)

s=Slide('Dataset','Paper: Table II; Section VI-B; source references [13], [62]–[64]',
'''These are the statistics of the datasets as reported in Table II, not counts of training or test samples. Bot-IoT uses Node-red to simulate IoT behavior and includes DoS, DDoS, reconnaissance and theft. ToN-IoT contains telemetry, operating-system logs and network traffic gathered at UNSW Canberra. Gas Pipeline is collected from a SCADA gas-pipeline testbed with network traffic and content fields. SWaT is a water-treatment testbed: seven normal-operation days and four attack-operation days with 36 attacks. Table II lists eight Gas Pipeline classes, while Section VI-D3 and Fig. 16 discuss binary normal/attack results; the conversion procedure is not explained. Do not silently change the reported class count. The Bot-IoT and ToN-IoT web addresses in the paper appear interchanged; this presentation does not reproduce those links.''')
s.table(['Dataset','Samples','Features','Classes'],[
    ['Bot-IoT','6,706,455','10','5'],['ToN-IoT','461,043','44','10'],
    ['Gas Pipeline','97,019','26','8'],['SWaT','944,919','51','2']],52,116,[260,252,170,174],rowh=40,size=21)
s.bullets(['Bot-IoT: simulated IoT traffic; DoS, DDoS, reconnaissance, and theft.',
           'ToN-IoT: telemetry, OS logs, and IoT network traffic.',
           'Gas Pipeline: network and content fields from a SCADA testbed.',
           'SWaT: water-treatment testbed; 7 normal days, 4 attack days, 36 attacks.'],x=52,y=337,w=856,size=18.5,gap=9)

s=Slide('Results','Paper: Tables IV, VI–IX; SWaT ACC from Table IX',
'''All values are the paper’s reported decimal scores, without converting scales or recomputing averages. Bot-IoT ACC/PRE/REC/F1=0.9832/0.9700/0.9724/0.9712. ToN-IoT=0.9959/0.9788/0.9822/0.9804. Gas Pipeline=0.9897/0.9843/0.9650/0.9744. SWaT PRE/REC/F1=0.9962/0.9969/0.9965 from Table VIII, with ACC=0.9992 from Table IX. On Bot-IoT the method leads ACC, REC and F1 but ranks third in PRE. On ToN-IoT it leads ACC and reported F1, with REC rank two and PRE rank four. On Gas Pipeline it leads ACC, PRE and F1, with REC rank two. On SWaT it leads all three metrics in Table VIII. The paper does not state macro/micro/weighted averaging for the multiclass metrics.''')
s.text('Reported scores of BPSO-AHDL-IDS',52,115,856,31,23,BLUE,True)
s.table(['Dataset','ACC','PRE','REC','F1'],[
    ['Bot-IoT','0.9832','0.9700','0.9724','0.9712'],
    ['ToN-IoT','0.9959','0.9788','0.9822','0.9804'],
    ['Gas Pipeline','0.9897','0.9843','0.9650','0.9744'],
    ['SWaT','0.9992*','0.9962','0.9969','0.9965']],52,169,[248,152,152,152,152],rowh=48,size=23)
s.text('*SWaT accuracy is reported in Table IX; Table VIII reports PRE, REC, and F1.',52,423,856,29,15,GRAY)
s.text('Best reported F1 in Tables IV, VI–VIII among methods with an available F1 value.',52,463,856,31,19,BLUE,True)

s=Slide('Discussion','Paper: Sections V-E, VI-C–E; Table V; Figs. 7–10, 12, 14',
'''The authors attribute the strong results to combining CNN and recurrent learning and automating model selection. The best candidates are reached at generations 8, 21, 11 and 16 on Bot-IoT, ToN-IoT, Gas Pipeline and SWaT, respectively, according to Section VI-C. One figure cross-reference in that discussion is inconsistent, so cite the section and the figure group. Table V is a Bot-IoT comparison: Friedman p=0.0013, Quade p=0.00012; BPSO ranks 1.5 and 1.8. Those are omnibus comparison results, not confidence intervals or evidence of every pairwise difference. Important exceptions: VCDL PRE=0.9752 versus 0.9700 on Bot-IoT; DPE-TIATI REC=0.9945 versus 0.9822 on ToN-IoT; Gas LSTM REC=0.9675 versus 0.9650. The authors discuss poorer detection of Theft and Mitm and the latter’s small number of samples. BPSO has high offline optimization costs, and model complexity is not an objective. Deployment concerns are discussed, not experimentally benchmarked.''')
s.sub('What the authors observe',52,112)
s.bullets(['CNN–RNN learning and automated design give strong overall performance.',
           'Best candidates reached at generations\n8 / 21 / 11 / 16 across the four datasets.',
           'Bot-IoT statistical tests: Friedman\np = 0.0013; Quade p = 0.00012.'],x=52,y=154,w=421,size=21,gap=19)
s.sub('Trade-offs and limitations',507,112)
s.bullets(['Not best on every metric: Bot-IoT PRE;\nToN-IoT and Gas Pipeline REC.',
           'Poorer detection for Theft and Mitm;\nMitm has few samples.',
           'BPSO adds offline computation;\nmodel complexity is not optimized.',
           'Real-time use, scalability, and limited\ndevice resources remain challenges.'],x=507,y=154,w=409,size=21,gap=16)

s=Slide('Comparative Results','Paper: selected rows from Tables IV, VI–IX; original reference numbers retained',
'''This compares selected existing methods with BGA-based and BPSO-based automated hybrid design. It is not a duplicate of the four-metric proposed-method table. Selected baseline F1: Bi-LSTM [66]=0.9602, FedHealth [70]=0.9790, LightGBM [79]=0.9293, ESN [84]=0.9900. BGA-AHDL-IDS F1: 0.9581, 0.9736, 0.9678, 0.9954. BPSO-AHDL-IDS F1: 0.9712, 0.9804, 0.9744, 0.9965. The baseline rows are explicitly selected, not a claim of a complete ranking: for example DPE-TIATI has no F1 in Table VI. BGA has higher Bot-IoT accuracy (0.9833 vs 0.9832) and precision (0.9859 vs 0.9700), and higher SWaT precision (0.9964 vs 0.9962); BPSO has the higher reported F1 on all four. Table IX indicates the SWaT differences are small. No fresh reruns or computed significance tests are represented here.''')
s.text('F1-score comparison with selected existing methods and BGA',52,115,856,37,23,BLUE,True)
s.table(['Dataset','Existing method','F1','BGA\nF1','BPSO\nF1'],[
    ['Bot-IoT','Bi-LSTM [66]','0.9602','0.9581','0.9712'],
    ['ToN-IoT','FedHealth [70]','0.9790','0.9736','0.9804'],
    ['Gas Pipeline','LightGBM [79]','0.9293','0.9678','0.9744'],
    ['SWaT','ESN [84]','0.9900','0.9954','0.9965']],52,172,[198,232,142,142,142],rowh=51,size=20.5)
s.bullets(['BPSO has the higher reported F1 than BGA on all four datasets.',
           'Trade-off: BGA has higher Bot-IoT ACC / PRE and SWaT PRE.'],x=52,y=444,w=856,size=18,gap=7)

s=Slide('Conclusion & Future Work','Paper: Sections V-E, VI-E, VII; source references [86], [87]',
'''The paper concludes that binary PSO can jointly select hybrid architectures and training hyperparameters for intrusion detection and obtain better or competitive performance across four datasets. The acknowledged practical limitation is the cost of the search and lack of a model-complexity objective. The three future directions explicitly in Section VII are: make models lightweight by treating number of parameters as a fitness objective; integrate decision fusion for direct online deployment; examine other optimizers, for example bacterial foraging optimization. Do not describe these future directions, or deployment suggestions such as edge processing and model pruning, as implemented experiments.''')
s.sub('Conclusion',52,112)
s.bullets(['BPSO automates joint selection of CNN–RNN architecture and training settings.',
           'Four datasets show better or competitive intrusion detection performance.',
           'High search cost and insufficiently lightweight models remain limitations.'],x=52,y=151,w=856,size=22,gap=13)
s.sub('Future work explicitly stated by the authors',52,322,w=856)
s.bullets(['Optimize the number of model parameters to develop lightweight hybrids.',
           'Integrate decision fusion for direct online deployment.',
           'Explore other optimizers, including bacterial foraging optimization.'],x=52,y=364,w=856,size=22,gap=12)

mainref='K.-D. Lu, Y.-W. Yang, G.-Q. Zeng, C. Peng, G.-G. Geng, and J. Weng, “BPSO-AHDL-IDS: Binary particle swarm optimization-based automated hybrid deep learning model for intrusion detection of Internet of Things,” IEEE Trans. Autom. Sci. Eng., vol. 22, pp. 15859–15877, 2025, doi: 10.1109/TASE.2025.3572510.'
refs=[
('[1]',mainref),
('[13]','N. Koroniotis, N. Moustafa, E. Sitnikova, and B. Turnbull, “Towards the development of realistic botnet dataset in the Internet of Things for network forensic analytics: Bot-iot dataset,” Future Gener. Comput. Syst., vol. 100, pp. 779–796, Nov. 2019.'),
('[62]','A. Alsaedi, N. Moustafa, Z. Tari, A. Mahmood, and A. Anwar, “TON IoT telemetry dataset: A new generation dataset of IoT and IIoT for data-driven intrusion detection systems,” IEEE Access, vol. 8, pp. 165130–165150, 2020.'),
('[63]','T. Morris and W. Gao, “Industrial control system traffic data sets for intrusion detection research,” in Proc. Int. Conf. Crit. Infrastruct. Protect., 2014, pp. 65–78.'),
('[64]','A. P. Mathur and N. O. Tippenhauer, “SWaT: A water treatment testbed for research and training on ICS security,” in Proc. Int. Workshop Cyber–Phys. Syst. Smart Water Netw. (CySWater), 2016, pp. 31–36.'),
('[32]','M. T. Nguyen and K. Kim, “Genetic convolutional neural network for intrusion detection systems,” Future Gener. Comput. Syst., vol. 113, pp. 418–427, Dec. 2020.')]
s=Slide('References','[1] is the main paper; other numbers follow its bibliography',
'''The main paper is the only technical source used to prepare the deck. The remaining references are transcribed from its bibliography, with their original reference numbers preserved for easy cross-checking. They have not been independently read or externally verified. The accompanying guide includes additional references for the methods selected on slide 11 and the authors’ future-work citations. The DOI is given only where present in the source.''')
y=110
for label,ref in refs:
    h=len(wrap(ref,805,15.3))*15.3*1.13+3
    s.text(label,52,y,44,23,15.3,BLUE,True)
    s.text(ref,101,y,805,h,15.3)
    y+=h+14

s=Slide('Thank You','Team CNS10  |  IIITDM Kancheepuram',
'''Invite questions on the model, BPSO encoding, evaluation, comparisons, or practical limitations. Acknowledge that this seminar summarizes the supplied paper. If asked for split percentages, class averaging, seed settings or runtime, say they are not specified rather than inventing details.''')
s.text('Thank You — Questions & Discussion',70,146,820,66,34,BLUE,True,align='center')
s.text('Team CNS10',70,241,820,40,27,BLUE,True,align='center')
s.text('CS23I1019 — Abdur Rahim\nCS23I1022 — Arpit Kumar Singh\nCS23I1007 — GOSALA BUELA',70,298,820,99,23,align='center',leading=1.3)
s.text('CS6103 — Computer and Network Security\nDepartment of Computer Science and Engineering\nIIITDM Kancheepuram',70,422,820,70,18,align='center',leading=1.15)

def run_xml(text,size,color,bold=False):
    return f'<a:r><a:rPr lang="en-US" sz="{round(size*100)}" b="{int(bold)}" dirty="0"><a:solidFill><a:srgbClr val="{color}"/></a:solidFill><a:latin typeface="Arial"/><a:ea typeface="Arial"/><a:cs typeface="Arial"/></a:rPr><a:t xml:space="preserve">{esc(text)}</a:t></a:r>'

def paras(text,size,color,bold=False,align='left',leading=1.13):
    al={'left':'l','right':'r','center':'ctr'}[align]
    return ''.join(f'<a:p><a:pPr algn="{al}" marL="0" indent="0"><a:lnSpc><a:spcPct val="{round(leading*100000)}"/></a:lnSpc><a:spcAft><a:spcPts val="0"/></a:spcAft><a:buNone/></a:pPr>{run_xml(t,size,color,bold)}<a:endParaRPr lang="en-US" sz="{round(size*100)}"/></a:p>' for t in text.split('\n'))

def xfrm(o):return f'<a:xfrm><a:off x="{emu(o["x"])}" y="{emu(o["y"])}"/><a:ext cx="{emu(o["w"])}" cy="{emu(o["h"])}"/></a:xfrm>'
def shape(o,i):
    body=f'<p:nvSpPr><p:cNvPr id="{i}" name="{o["kind"]} {i}"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
    geom='<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
    if o['kind']=='rect':
        return f'<p:sp>{body}<p:spPr>{xfrm(o)}{geom}<a:solidFill><a:srgbClr val="{o["color"]}"/></a:solidFill><a:ln><a:noFill/></a:ln></p:spPr></p:sp>'
    return f'<p:sp>{body}<p:spPr>{xfrm(o)}{geom}<a:noFill/><a:ln><a:noFill/></a:ln></p:spPr><p:txBody><a:bodyPr wrap="square" lIns="0" rIns="0" tIns="0" bIns="0" anchor="t"><a:noAutofit/></a:bodyPr><a:lstStyle/>{paras(o["text"],o["size"],o["color"],o["bold"],o["align"],o["leading"])}</p:txBody></p:sp>'
def table_xml(o,i):
    rows=[]
    for ri,row in enumerate([o['headers']]+o['rows']):
        cells=[]
        for ci,t in enumerate(row):
            bg=BLUE if ri==0 else ('F0F4F8' if ri%2 else 'FFFFFF')
            color='FFFFFF' if ri==0 else BLACK
            bold=ri==0 or ci==len(row)-1
            cells.append(f'<a:tc><a:txBody><a:bodyPr lIns="{emu(10)}" rIns="{emu(8)}" tIns="{emu(3)}" bIns="{emu(3)}" anchor="ctr"/><a:lstStyle/>{paras(str(t),o["size"] if ri else o["size"]-1,color,bold,"left" if ci<2 and len(row)==5 and "Existing" in o["headers"][1] else ("left" if ci==0 else "center"),1.03)}</a:txBody><a:tcPr><a:lnL w="6350"><a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill></a:lnL><a:lnR w="6350"><a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill></a:lnR><a:lnT w="6350"><a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill></a:lnT><a:lnB w="6350"><a:solidFill><a:srgbClr val="{LINE}"/></a:solidFill></a:lnB><a:solidFill><a:srgbClr val="{bg}"/></a:solidFill></a:tcPr></a:tc>')
        rows.append(f'<a:tr h="{emu(o["rowh"])}">{"".join(cells)}</a:tr>')
    grid=''.join('<a:gridCol w="'+emu(w)+'"/>' for w in o['widths'])
    return f'<p:graphicFrame><p:nvGraphicFramePr><p:cNvPr id="{i}" name="Editable table {i}"/><p:cNvGraphicFramePr/><p:nvPr/></p:nvGraphicFramePr><p:xfrm><a:off x="{emu(o["x"])}" y="{emu(o["y"])}"/><a:ext cx="{emu(o["w"])}" cy="{emu(o["h"])}"/></p:xfrm><a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/table"><a:tbl><a:tblPr firstRow="1" bandRow="1"/><a:tblGrid>{grid}</a:tblGrid>{"".join(rows)}</a:tbl></a:graphicData></a:graphic></p:graphicFrame>'
def picture_xml(o,i,rid):
    return f'<p:pic><p:nvPicPr><p:cNvPr id="{i}" name="Paper Fig. 6" descr="Original paper Figure 6: binary update changes a GRU component to LSTM."/><p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr/></p:nvPicPr><p:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></p:blipFill><p:spPr>{xfrm(o)}<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>'
group='<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
def relationships(entries):return '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'+''.join(f'<Relationship Id="{rid}" Type="{R}/{typ}" Target="{target}"/>' for rid,typ,target in entries)+'</Relationships>'

theme=f'''<a:theme xmlns:a="{A}" name="CNS10 Academic"><a:themeElements><a:clrScheme name="Academic"><a:dk1><a:srgbClr val="111111"/></a:dk1><a:lt1><a:srgbClr val="FFFFFF"/></a:lt1><a:dk2><a:srgbClr val="15385E"/></a:dk2><a:lt2><a:srgbClr val="F0F4F8"/></a:lt2>{''.join(f'<a:accent{i}><a:srgbClr val="{c}"/></a:accent{i}>' for i,c in enumerate(['15385E','42688D','73879B','A2B2C2','566374','D4DDE6'],1))}<a:hlink><a:srgbClr val="15385E"/></a:hlink><a:folHlink><a:srgbClr val="566374"/></a:folHlink></a:clrScheme><a:fontScheme name="Arial"><a:majorFont><a:latin typeface="Arial"/><a:ea typeface=""/><a:cs typeface=""/></a:majorFont><a:minorFont><a:latin typeface="Arial"/><a:ea typeface=""/><a:cs typeface=""/></a:minorFont></a:fontScheme><a:fmtScheme name="Academic"><a:fillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:gradFill><a:gsLst><a:gs pos="0"><a:schemeClr val="phClr"/></a:gs><a:gs pos="100000"><a:schemeClr val="phClr"/></a:gs></a:gsLst><a:lin ang="0" scaled="1"/></a:gradFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:fillStyleLst><a:lnStyleLst>{''.join('<a:ln w="12700"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:prstDash val="solid"/></a:ln>' for _ in range(3))}</a:lnStyleLst><a:effectStyleLst>{''.join('<a:effectStyle><a:effectLst/></a:effectStyle>' for _ in range(3))}</a:effectStyleLst><a:bgFillStyleLst>{''.join('<a:solidFill><a:schemeClr val="phClr"/></a:solidFill>' for _ in range(3))}</a:bgFillStyleLst></a:fmtScheme></a:themeElements></a:theme>'''

def build():
    files={}
    def put(path,s):files[path]=s.encode('utf-8') if isinstance(s,str) else s
    put('_rels/.rels',relationships([('rId1','officeDocument','ppt/presentation.xml'),('rId2','metadata/core-properties','docProps/core.xml')]).replace(f'{R}/metadata/core-properties','http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties'))
    put('docProps/core.xml','<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>CNS10 — BPSO-AHDL-IDS Research Seminar</dc:title><dc:creator>Team CNS10</dc:creator><dc:description>14-slide seminar based entirely on the supplied IEEE research paper. Includes editable text and tables, source attributions, and speaker notes.</dc:description></cp:coreProperties>')
    put('ppt/theme/theme1.xml',theme)
    cmap='<p:clrMap accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" bg1="lt1" bg2="lt2" folHlink="folHlink" hlink="hlink" tx1="dk1" tx2="dk2"/>'
    put('ppt/slideMasters/slideMaster1.xml',f'<p:sldMaster {NS}><p:cSld><p:bg><p:bgPr><a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill><a:effectLst/></p:bgPr></p:bg><p:spTree>{group}</p:spTree></p:cSld>{cmap}<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst><p:txStyles><p:titleStyle/><p:bodyStyle/><p:otherStyle/></p:txStyles></p:sldMaster>')
    put('ppt/slideMasters/_rels/slideMaster1.xml.rels',relationships([('rId1','slideLayout','../slideLayouts/slideLayout1.xml'),('rId2','theme','../theme/theme1.xml')]))
    put('ppt/slideLayouts/slideLayout1.xml',f'<p:sldLayout {NS} type="blank" preserve="1"><p:cSld name="Blank"><p:spTree>{group}</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>')
    put('ppt/slideLayouts/_rels/slideLayout1.xml.rels',relationships([('rId1','slideMaster','../slideMasters/slideMaster1.xml')]))
    note_body=f'<p:sp><p:nvSpPr><p:cNvPr id="2" name="Notes Body"/><p:cNvSpPr txBox="1"/><p:nvPr><p:ph type="body" idx="1"/></p:nvPr></p:nvSpPr><p:spPr><a:xfrm><a:off x="457200" y="4267200"/><a:ext cx="5943600" cy="4267200"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr><p:txBody><a:bodyPr/><a:lstStyle/><a:p/></p:txBody></p:sp>'
    put('ppt/notesMasters/notesMaster1.xml',f'<p:notesMaster {NS}><p:cSld><p:spTree>{group}{note_body}</p:spTree></p:cSld>{cmap}<p:notesStyle/></p:notesMaster>')
    put('ppt/notesMasters/_rels/notesMaster1.xml.rels',relationships([('rId1','theme','../theme/theme1.xml')]))
    slist=''.join(f'<p:sldId id="{255+i}" r:id="rId{i}"/>' for i in range(1,15))
    put('ppt/presentation.xml',f'<p:presentation {NS}><p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId15"/></p:sldMasterIdLst><p:notesMasterIdLst><p:notesMasterId r:id="rId16"/></p:notesMasterIdLst><p:sldIdLst>{slist}</p:sldIdLst><p:sldSz cx="{emu(W)}" cy="{emu(H)}" type="screen16x9"/><p:notesSz cx="6858000" cy="9144000"/><p:defaultTextStyle><a:defPPr><a:defRPr lang="en-US"/></a:defPPr></p:defaultTextStyle></p:presentation>')
    put('ppt/_rels/presentation.xml.rels',relationships([(f'rId{i}','slide',f'slides/slide{i}.xml') for i in range(1,15)]+[('rId15','slideMaster','slideMasters/slideMaster1.xml'),('rId16','notesMaster','notesMasters/notesMaster1.xml')]))
    for si,s in enumerate(slides,1):
        entries=[('rId1','slideLayout','../slideLayouts/slideLayout1.xml'),('rId2','notesSlide',f'../notesSlides/notesSlide{si}.xml')]
        shapes=[]
        for oi,o in enumerate(s.items,2):
            if o['kind']=='image':
                rid=f'rId{len(entries)+1}';name=Path(o['path']).name
                entries.append((rid,'image',f'../media/{name}'));put(f'ppt/media/{name}',(ROOT/o['path']).read_bytes());shapes.append(picture_xml(o,oi,rid))
            elif o['kind']=='table':shapes.append(table_xml(o,oi))
            else:shapes.append(shape(o,oi))
        put(f'ppt/slides/slide{si}.xml',f'<p:sld {NS}><p:cSld name="{esc(s.title)}"><p:bg><p:bgPr><a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill><a:effectLst/></p:bgPr></p:bg><p:spTree>{group}{"".join(shapes)}</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>')
        put(f'ppt/slides/_rels/slide{si}.xml.rels',relationships(entries))
        note=f'<p:sp><p:nvSpPr><p:cNvPr id="2" name="Notes Text"/><p:cNvSpPr txBox="1"/><p:nvPr><p:ph type="body" idx="1"/></p:nvPr></p:nvSpPr><p:spPr/><p:txBody><a:bodyPr/><a:lstStyle/>{paras(s.notes,12,BLACK)}</p:txBody></p:sp>'
        put(f'ppt/notesSlides/notesSlide{si}.xml',f'<p:notes {NS}><p:cSld><p:spTree>{group}{note}</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:notes>')
        put(f'ppt/notesSlides/_rels/notesSlide{si}.xml.rels',relationships([('rId1','notesMaster','../notesMasters/notesMaster1.xml'),('rId2','slide',f'../slides/slide{si}.xml')]))
    types={'ppt/presentation.xml':'presentation.main','ppt/slideMasters/slideMaster1.xml':'slideMaster','ppt/slideLayouts/slideLayout1.xml':'slideLayout','ppt/notesMasters/notesMaster1.xml':'notesMaster','ppt/theme/theme1.xml':'theme'}
    types.update({f'ppt/slides/slide{i}.xml':'slide' for i in range(1,15)})
    types.update({f'ppt/notesSlides/notesSlide{i}.xml':'notesSlide' for i in range(1,15)})
    overrides=''.join(f'<Override PartName="/{p}" ContentType="application/vnd.openxmlformats-officedocument.{"theme+xml" if t=="theme" else "presentationml."+t+"+xml"}"/>' for p,t in types.items())
    put('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/><Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'+overrides+'</Types>')
    with zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED) as z:
        for p,data in files.items():z.writestr(p,data)
    (ROOT/'slide_content.json').write_text(json.dumps([dict(number=i,title=s.title,source=s.source,notes=s.notes,items=s.items) for i,s in enumerate(slides,1)],indent=2),encoding='utf-8')

def preview():
    pdf=ROOT/'CNS10_BPSO_AHDL_IDS_Slides.pdf'
    c=canvas.Canvas(str(pdf),pagesize=(W,H));c.setTitle('CNS10 BPSO-AHDL-IDS — Slide Handout');c.setAuthor('Team CNS10')
    issues=[]
    def drawtext(o,cell=False):
        size=o['size'];font='Arial-Bold' if o.get('bold') else 'Arial';leading=o.get('leading',1.13)*size
        lines=wrap(o['text'],o['w'],size,o.get('bold',False))
        if len(lines)*leading>o['h']+4:issues.append(f'Text height: slide {si}: {o["text"][:55]} ({len(lines)*leading:.1f}>{o["h"]})')
        c.setFillColor(HexColor('#'+o['color']));c.setFont(font,size)
        for li,line in enumerate(lines):
            x=o['x'];y=H-o['y']-size-li*leading
            if o.get('align')=='center':c.drawCentredString(x+o['w']/2,y,line)
            elif o.get('align')=='right':c.drawRightString(x+o['w'],y,line)
            else:c.drawString(x,y,line)
    for si,s in enumerate(slides,1):
        for o in s.items:
            if o['x']<0 or o['y']<0 or o['x']+o['w']>W+1 or o['y']+o['h']>H+1:issues.append(f'Bounds: slide {si}, {o.get("text",o["kind"])}')
            if o['kind']=='rect':c.setFillColor(HexColor('#'+o['color']));c.rect(o['x'],H-o['y']-o['h'],o['w'],o['h'],fill=1,stroke=0)
            elif o['kind']=='text':drawtext(o)
            elif o['kind']=='image':c.drawImage(str(ROOT/o['path']),o['x'],H-o['y']-o['h'],o['w'],o['h'])
            else:
                for ri,row in enumerate([o['headers']]+o['rows']):
                    x=o['x'];y=o['y']+ri*o['rowh']
                    for ci,t in enumerate(row):
                        wid=o['widths'][ci];bg=BLUE if ri==0 else (PALE if ri%2 else 'FFFFFF')
                        c.setFillColor(HexColor('#'+bg));c.rect(x,H-y-o['rowh'],wid,o['rowh'],fill=1,stroke=0)
                        c.setStrokeColor(HexColor('#'+LINE));c.setLineWidth(.5);c.line(x,H-y-o['rowh'],x+wid,H-y-o['rowh'])
                        sz=o['size'] if ri else o['size']-1;bold=ri==0 or ci==len(row)-1
                        al='left' if ci==0 or (ci==1 and len(row)==5 and 'Existing' in o['headers'][1]) else 'center'
                        n=len(wrap(str(t),wid-18,sz,bold));ht=n*sz*1.03
                        drawtext(dict(text=str(t),x=x+10,y=y+(o['rowh']-ht)/2,w=wid-18,h=ht+3,size=sz,color='FFFFFF' if ri==0 else BLACK,bold=bold,align=al,leading=1.03),True)
                        x+=wid
        c.showPage()
    c.save()
    (ROOT/'layout_check.txt').write_text('\n'.join(issues) if issues else 'PASS: 14 slides; all shapes inside slide bounds; all text fits estimated layout.\n')
    print('\n'.join(issues) if issues else 'Layout check passed')
    print(OUT);print(pdf)

if __name__=='__main__':
    assert len(slides)==14
    build();preview()
