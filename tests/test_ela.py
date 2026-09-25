from pathlib import Path
from PIL import Image
from src.document.ela import compute_ela

def test_ela(tmp_path):
    p=tmp_path/"x.jpg"
    out=tmp_path/"ela.jpg"
    Image.new("RGB",(100,100),"white").save(p)
    result=compute_ela(p,out)
    assert result.shape[0]==100
    assert out.exists()
