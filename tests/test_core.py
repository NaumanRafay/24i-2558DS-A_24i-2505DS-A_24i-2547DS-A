import unittest,random
from src.inventory import load
from src.scheduling import schedule
from src.emergency_queue import release
from src.routes import route
from src.ordering import merge_sort
from tests.reference import oracles

class CoreTests(unittest.TestCase):
    def test_touching(self):
        self.assertEqual(schedule([{'window_id':1,'start':0,'finish':5},{'window_id':2,'start':5,'finish':9}])['count'],2)
    def test_single_item_not_reused(self):
        self.assertEqual(load([{'crate_id':1,'weight':2,'value':3}],4)['objective'],3)
    def test_destination_penalty(self):
        self.assertEqual(route([{'loc_id':0,'penalty':0},{'loc_id':1,'penalty':6}],[{'road_no':0,'u':0,'v':1,'minutes':1}],1)['cost'],7)
    def test_alarm_tie(self):
        a=[{'alarm_id':2,'tick':0,'priority':10},{'alarm_id':1,'tick':0,'priority':10}]
        self.assertEqual([x['alarm_id'] for x in release(a)['trace']],[1,2])
    def test_empty(self):
        self.assertEqual(load([],0)['value'],0);self.assertEqual(schedule([])['count'],0);self.assertEqual(release([])['trace'],[])
    def test_invalid(self):
        with self.assertRaises(ValueError):load([{'crate_id':1,'weight':0,'value':1}],2)
        with self.assertRaises(ValueError):release([{'alarm_id':1,'tick':0,'priority':11}])
    def test_sort(self):
        self.assertEqual(merge_sort([5,1,4,1],lambda a,b:a<b),[1,1,4,5])
    def test_random_inventory(self):
        rng=random.Random(62)
        for _ in range(40):
            a=[{'crate_id':i,'weight':rng.randint(1,8),'value':rng.randint(0,15)} for i in range(8)];W=rng.randint(0,20)
            r=load(a,W);self.assertEqual(r['value'],oracles.cargo(a,W));self.assertEqual(len(set(r['ids'])),len(r['ids'])); self.assertLessEqual(r['weight'],W)
    def test_random_windows(self):
        rng=random.Random(62)
        for _ in range(30):
            a=[]
            for i in range(8):
                start=rng.randrange(20);a.append({'window_id':i,'start':start,'finish':start+rng.randint(1,10)})
            self.assertEqual(schedule(a)['count'],oracles.windows(a))
    def test_random_alarms(self):
        rng=random.Random(62)
        for _ in range(20):
            a=[{'alarm_id':i,'tick':rng.randrange(12),'priority':rng.randint(1,10)} for i in range(30)]
            for baseline in [False,True]:self.assertEqual([(x['service_tick'],x['alarm_id']) for x in release(a,baseline)['trace']],oracles.alarms(a))
    def test_routes_reference(self):
        rng=random.Random(62)
        for _ in range(15):
            loc=[{'loc_id':i,'penalty':rng.choice([0,2,6])} for i in range(7)]
            roads=[{'road_no':i,'u':i,'v':i+1,'minutes':rng.randint(1,20)} for i in range(6)]
            roads.append({'road_no':6,'u':0,'v':6,'minutes':60})
            d=oracles.distances(loc,roads)
            for target in range(7):self.assertEqual(route(loc,roads,target)['cost'],d[target])
    def test_unreachable(self):
        r=route([{'loc_id':0,'penalty':0},{'loc_id':3,'penalty':0}],[],3)
        self.assertEqual(r['status'],'UNREACHABLE');self.assertIsNone(r['cost'])

if __name__=='__main__':unittest.main()
