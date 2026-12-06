import unittest
from extractor import parse
class TestParser(unittest.TestCase):
    def test_metadata(self):
        r=parse('<title>Test</title><meta name="description" content="Hello"><a href="/a">A</a><script type="application/ld+json">{"x":1}</script>','https://example.com')
        self.assertEqual(r['title'],'Test')
        self.assertEqual(r['description'],'Hello')
        self.assertEqual(r['links'][0]['url'],'https://example.com/a')
        self.assertEqual(r['structured'],[{'x':1}])
if __name__=='__main__': unittest.main()
