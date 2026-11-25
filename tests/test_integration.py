import unittest,json,tempfile,csv
from copy import deepcopy
from pathlib import Path
from src.campaign import world,run_day
from src.data_loader import sample,read_rows
from src.routes import route
from src.validation import validate

def fixture():
    cid='test';meta={'case_id':cid,'capacity':5,'target_0':1,'target_1':2,'target_2':1}
    return {'cases':[meta],'locations':[{'case_id':cid,'loc_id':i,'penalty':0 if i==0 else 2} for i in range(3)],'roads':[{'case_id':cid,'road_no':i,'u':i,'v':i+1,'minutes':3} for i in range(2)],'waves':[{'case_id':cid,'wave_no':i,'road_no':i} for i in range(2)],'crates':[{'case_id':cid,'crate_id':1,'cat':2,'weight':2,'value':10}],'windows':[{'case_id':cid,'window_id':1,'start':0,'finish':5,'value':1},{'case_id':cid,'window_id':2,'start':5,'finish':10,'value':1}],'incidents':[{'case_id':cid,'alarm_id':1,'priority':2,'tick':0}],'claims':[]}

class IntegrationTests(unittest.TestCase):
    def test_calendar(self):
        base=fixture();copy=deepcopy(base)
        for day in range(1,8):
            c,blocked,target,mapping=world(base,day)
            self.assertEqual(c['roads'][0]['minutes'],5 if day==2 else 3)
            self.assertEqual(c['locations'][1]['penalty'],4 if day==4 else 2)
            self.assertEqual(c['crates'][0]['value'],30 if day==5 else 10)
            self.assertEqual(len(c['incidents']),2 if day in (2,5) else 1)
            self.assertTrue(all((w['window_id']+day)%5 for w in c['windows']))
        self.assertEqual(base,copy)
        self.assertEqual(world(base,6)[1],world(base,7)[1])
    def test_one_based_adapter(self):
        a=fixture();b=deepcopy(a)
        for wave in b['waves']:wave['wave_no']+=1
        for day in range(1,8):self.assertEqual(world(a,day)[1],world(b,day)[1])
    def test_wave_modulo(self):
        for q in [2,3,4,5]:
            c=fixture();c['waves']=[{'wave_no':i,'road_no':i} for i in range(q)]
            self.assertEqual(world(c,5)[1],{3%q})
    def test_skip_and_day7(self):
        c=fixture();self.assertEqual(run_day(c,7)['load']['ids'],[])
        self.assertEqual(run_day(c,6)['route']['status'],'UNREACHABLE')
        self.assertEqual(len(run_day(c,6)['alarms']['trace']),1)
    def test_repeat(self):self.assertEqual(run_day(fixture(),1),run_day(fixture(),1))
    def test_bad_refs(self):
        c=fixture();c['roads'][0]['v']=999
        with self.assertRaises(ValueError):validate(c)
    def test_duplicate_roads(self):
        c=fixture();c['roads'].append(c['roads'][0])
        with self.assertRaises(ValueError):route(c['locations'],c['roads'],1)
    def test_sampling(self):
        rows=[{'case_id':str(i),'tier':'S'} for i in range(30)]
        self.assertEqual(sample(rows,'S',3),['6','13','20'])
    def test_string_ids_and_fraction(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'input.csv';p.write_text('case_id,group_no,orig_case_id,capacity\n43R-00,43R,020-00,5\n')
            r=list(read_rows(p))[0];self.assertEqual(r['group_no'],'43R');self.assertEqual(r['orig_case_id'],'020-00')
            p.write_text('case_id,capacity\nx,1.5\n')
            with self.assertRaises(ValueError):list(read_rows(p))
