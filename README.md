# taisho_room

依照一張大正時代洋館書房的照片，按真實尺寸重建的即時 3D 場景。

## 觀看

瀏覽器不允許直接從檔案開啟，需要一個本機伺服器：

```bash
python3 -m http.server 8000
```

再開 <http://localhost:8000>。拖曳環顧、滾輪或雙指縮放、右鍵拖曳平移、雙擊對焦物件；下方可切換視點、檯燈、日夜。

## 做法

- `blender/textures.py`：以程式產生所有材質（木紋、彩繪玻璃、地毯、蕾絲、瓷器花樣、書頁…），沒有使用外部素材。
- `blender/scene.py`、`furniture.py`、`tabletop.py`：以 Blender Python 建模，單位為公尺；相機由照片的消失點反推。
- `blender/bake.py`、`post.py`：Cycles 計算全域光照，日光與檯燈分開烘焙成兩組光照圖，所以能獨立開關。
- `main.js`：three.js 檢視器（光照圖、盒狀投影反射、桌面平面反射、蒸氣、鐘擺、底片調色）。
- `blender/render.py`：從照片視角輸出路徑追蹤靜態圖。

## 重新產生

```bash
pip install bpy numpy scipy scikit-image pillow opencv-python-headless
```

```bash
python3 blender/textures.py
```

```bash
bash blender/bake.sh 1 4
```
