from datetime import date, timedelta
import unittest
from overview import streak, languages

class DashboardTests(unittest.TestCase):
    def test_streak(self):
        for tail, expected in [([1,1,1,0,3,1],(2,3)),([2,1,0],(2,2)),([1,0,0],(0,1)),([], (0,0)),([1]*366,(365,365))]:
            values = ([0]*365 + tail)[-365:]
            days = {(date(2026,1,1)+timedelta(days=i)).isoformat():v for i,v in enumerate(values)}
            self.assertEqual(streak(days)[2:], expected)

    def test_languages(self):
        def repo(fork,code):
            return dict(isFork=fork,languages=dict(totalSize=sum(code.values()),edges=[
                dict(size=n,node=dict(name=k)) for k,n in code.items()]))
        data = [repo(True,{'JS':800}),repo(False,{'A':8,'B':7,'C':5,'D':4,'E':2,'F':1}),repo(False,{'C':5})]
        self.assertEqual(languages(data),[('C',10),('A',8),('B',7),('D',4),('Other',3)])

if __name__=='__main__':
    unittest.main()
