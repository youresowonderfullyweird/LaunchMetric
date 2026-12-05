"""Download a reproducible financial report from the current simulation request."""
from io import BytesIO
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.graphics.shapes import Drawing, Line, String, PolyLine
from app.engine import detect_risks
from app.schemas import SimulationRequest
from .cache import cache

def build_report(request: SimulationRequest) -> bytes:
    z=cache.get(request); a=request.assumptions; c=z.currency
    buf=BytesIO(); styles=getSampleStyleSheet(); story=[]
    def p(text,style='BodyText'):
        story.append(Paragraph(escape(str(text)),styles[style]))
    def table(rows):
        t=Table(rows,repeatRows=1,colWidths=[140]+[105]*(len(rows[0])-1));t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#28563d')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('FONTSIZE',(0,0),(-1,-1),9),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.whitesmoke,colors.white]),('BOTTOMPADDING',(0,0),(-1,-1),8)]));story.append(t);story.append(Spacer(1,12))
    def m(v):return f'{c} {v:,.0f}'
    p('LaunchMetric | Intelligence Engine','Title');p(a.business.name,'Heading1');p('Conditional 36-month forecast. Not a guarantee. Taxes and financing costs are not separately modelled.');p(f'Target region: {a.business.location}');p(f'User / reviewed initial investment: {m(a.capital.initial_capital.value)}; expected funding (not secured): {m(a.business.expected_funding or 0)}.');p(f'Simulated starting capital: {m(request.overrides.capital if request.overrides.capital is not None else a.capital.initial_capital.value)}; setup cost: {m(a.capital.setup_cost.value)}.');p(f'Monte Carlo survival: {z.kpis.survival_probability:.1%} ({z.montecarlo.runs} paths).')
    names=['best','realistic','worst']; rows=[['Metric',*names]]
    for title,fn in [('Revenue',lambda k:m(k.total_revenue)),('Operating cost',lambda k:m(k.total_cost)),('Net after setup',lambda k:m(k.total_profit-a.capital.setup_cost.value)),('Final cash',lambda k:m(k.final_cash)),('Operating break-even',lambda k:str(k.break_even_month or 'Not reached'))]:rows.append([title,*[fn(getattr(z.kpis,n)) for n in names]])
    table(rows);p('Year-wise operating profit','Heading2');table([['Year',*names]]+[[str(y+1),*[m(sum(getattr(z.scenarios,n).profit[y*12:y*12+12])) for n in names]] for y in range(3)])
    p('Cash trajectories','Heading2'); d=Drawing(450,180); series=[getattr(z.scenarios,n).cash for n in names]; lo=min(0,*[min(s) for s in series]);hi=max(1,*[max(s) for s in series]); scale=lambda v:20+140*(v-lo)/(hi-lo);d.add(Line(35,scale(0),440,scale(0),strokeColor=colors.grey));
    for i,(n,s,col) in enumerate(zip(names,series,['#43835d','#9b805e','#c36c64'])):
        d.add(PolyLine([(35+j*405/35,scale(v)) for j,v in enumerate(s)],strokeColor=colors.HexColor(col),strokeWidth=1.5));d.add(String(35+i*130,5,n,fillColor=colors.HexColor(col),fontSize=9))
    d.add(String(0,165,m(hi),fontSize=8));d.add(String(0,10,m(lo),fontSize=8));story.append(d)
    p('Detected risks','Heading2'); risks=detect_risks(request,z)
    for risk in risks:p(f'{risk.severity}: {risk.title} — {risk.description}')
    if not risks:p('No risk rules triggered; this is not proof of viability.')
    from app.ai.advise import advise
    p("Simulation-tested strategy experiments", "Heading2")
    for rec in advise(request, None):
        p(f"{rec.title}: {rec.rationale} | survival change {rec.verified_impact*100:+.1f} percentage points")
    p('Evidence and assumptions','Heading2');p('Search snippets and user-supplied evidence require independent verification. Regional comparisons require separate regional inputs. Historical annual series unavailable.')
    for e in a.evidence:p(f'{e.field}: {e.value} {e.unit} | {e.source} | {e.url}')
    for section in ['market','pricing','costs','funnel','capital','competition','uncertainty']:
        p(section,'Heading3')
        for key,value in getattr(a,section).__dict__.items():
            if hasattr(value,'value'):p(f'{key}: {value.value} | {value.rationale}')
    SimpleDocTemplate(buf,pagesize=A4,rightMargin=40,leftMargin=40,topMargin=35,bottomMargin=35).build(story)
    return buf.getvalue()
