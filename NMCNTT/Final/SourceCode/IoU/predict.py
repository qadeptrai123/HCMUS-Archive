import os
import cv2
import numpy as np
import pandas as pd
import tensorflow as tf
import pytesseract as pt
import plotly.express as px
import plotly.io as pio
import matplotlib.pyplot as plt
import xml.etree.ElementTree as xet
import easyocr as eo


from glob import glob
from skimage import io
from shutil import copy
from paddleocr import PaddleOCR
ocr = PaddleOCR()
# from tensorflow.keras.models import Model
# from tensorflow.keras.callbacks import TensorBoard
# from tensorflow.keras.applications import InceptionResNetV2
# from tensorflow.keras.layers import Dense, Dropout, Flatten, Input
# from tensorflow.keras.preprocessing.image import load_img, img_to_array


#eo.download_and_install_model('craft', 'craft_mlt_25k.pth')
# settings
INPUT_WIDTH = 640
INPUT_HEIGHT = 640

# LOAD THE IMAGE
#img = io.imread('TEST/TEST.jpg')

#fig = px.imshow(img)
#fig.update_layout(width=700, height=400, margin=dict(l=10, r=10, b=10, t=10))
#fig.update_xaxes(showticklabels=False).update_yaxes(showticklabels=False)
#fig.show()

# LOAD YOLO MODEL
net = cv2.dnn.readNetFromONNX('./Model3/weights/best.onnx')
net.setPreferableBackend(cv2.dnn.DNN_BACKEND_OPENCV)
net.setPreferableTarget(cv2.dnn.DNN_TARGET_CPU)

pt.pytesseract.tesseract_cmd = r'C:\Users\beose\AppData\Local\Programs\Tesseract-OCR\tesseract.exe'
myconfig = r'--oem 3 --psm 11'
#myconfig += r' -l eng'
#myconfig += r' --c tessedit_char_whitelist=0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'

cropped_path = ""

# extrating text
def extract_text(image, bbox, ind):
    x,y,w,h = bbox
    roi = image[y:y+h, x:x+w]
    if not roi.size:
        #print(f"Empty ROI for index {ind}")
        return 0
    
    roi = cv2.cvtColor(roi, cv2.COLOR_BGR2RGB)
    height, width, _ = roi.shape
    if height < 88:
        c = 88/height
        roi = cv2.resize(roi, None, fx = c, fy = c)
    res = ocr.ocr(roi)

    if res is not None:
        txt = ''
        for line in res:
            if line is not None:
                for word_info in line:
                    txt += word_info[-1][0]
        if len(txt) < 3: 
            return 0
        #print(txt)
        
        io.imsave('./static/cropped/' + str(ind) + '.jpeg', roi)
        return 1
    else:
        return 0
    

def get_text(image, bbox):
    x,y,w,h = bbox
    roi = image[y-10:y+h+10, x-10:x+w+10]
    if not roi.size:
        #print(f"Empty ROI for index {ind}")
        return 0
   
    roi = cv2.cvtColor(roi, cv2.COLOR_BGR2RGB)
    height, width, _ = roi.shape
    if height < 88:
        c = 88/height
        roi = cv2.resize(roi, None, fx = c, fy = c)
    res = ocr.ocr(roi)
    
    #io.imsave('./static/cropped/' + str(ind) + '.jpeg', roi)
    if res is not None:
        txt = ''
        for line in res:
            if line is not None:
                for word_info in line:
                    txt += word_info[-1][0]
        if len(txt) < 3: 
            return ''
        return txt
    else:
        return ''

def get_detections(img, net):
    # 1.CONVERT IMAGE TO YOLO FORMAT
    image = img.copy()
    row, col, d = image.shape

    max_rc = max(row,col)
    input_image = np.zeros((max_rc, max_rc, 3), dtype = np.uint8)
    input_image[0:row, 0:col] = image[:, :, :3]

    # 2. GET PREDICTION FROM YOLO MODEL
    blob = cv2.dnn.blobFromImage(input_image, 1/255, (INPUT_WIDTH, INPUT_HEIGHT), swapRB=True, crop=False)
    net.setInput(blob)
    preds = net.forward()
    detections = preds[0]
    #print(preds[0]);
    # print(preds[0])
    # print('\n')
    #print(detections)
    return input_image, detections

def non_maximum_supression(input_image,detections):

    # 3. FILTER DETECTIONS BASED ON CONFIDENCE AND PROBABILIY SCORE

    # center x, center y, w , h, conf, proba
    boxes = []
    confidences = []

    image_w, image_h = input_image.shape[:2]
    x_factor = image_w/INPUT_WIDTH
    y_factor = image_h/INPUT_HEIGHT

    for i in range(len(detections)):
        row = detections[i]
        #print(row)
        confidence = row[4] # confidence of detecting license plate
        if confidence > 0.4:
            class_score = row[5] # probability score of license plate
            if class_score > 0.25:
                cx, cy , w, h = row[0:4]
                #print(cx, cy, w, h)
                left = int((cx - 0.5*w)*x_factor)
                top = int((cy-0.5*h)*y_factor)
                width = int(w*x_factor)
                height = int(h*y_factor)
                box = np.array([cx, cy, w, h])
                #print(box)
                #print('\n')
                confidences.append(confidence)
                boxes.append(box)

    # 4.1 CLEAN
    boxes_np = np.array(boxes).tolist()
    confidences_np = np.array(confidences).tolist()

    # 4.2 NMS
    index = cv2.dnn.NMSBoxes(boxes_np, confidences_np, 0.25, 0.45)
    
        
    return boxes_np, confidences_np, index


# predictions flow with return result
def yolo_predictions(img, net):
    # step-1: detections
    input_image, detections = get_detections(img,net)
    # step-2: NMS
    boxes_np, confidences_np, index = non_maximum_supression(input_image, detections)
    # # step-3: Drawings
    # result_img, cnt = drawings(img,boxes_np,confidences_np,index, type_input)
    return boxes_np, confidences_np, index

# test
#img = io.imread('TEST/TEST.jpeg')
#results, cnt = yolo_predictions(img, net, 0)
#io.imsave('./RESULT/abc.jpeg', img)
#print(cnt)
# fig = px.imshow(img)
# fig.update_layout(width=700, height=400, margin=dict(l=10, r=10, b=10, t=10))
# fig.update_xaxes(showticklabels=False).update_yaxes(showticklabels=False)
# fig.show()   

def calculate_iou(box1, box2):
    x1, y1, x2, y2 = box1
    x3, y3, x4, y4 = box2
    #print(box1, box2)

    # Tính toán tọa độ của bounding box giao nhau
    xi1 = max(x1, x3)
    yi1 = max(y1, y3)
    xi2 = min(x2, x4)
    yi2 = min(y2, y4)
    
    # Tính diện tích của bounding box giao nhau và hợp nhất
    area_intersection = max(0, (xi2-xi1) * (yi2-yi1))
    area_union = (x2-x1) * (y2-y1) + (x4-x3) * (y4-y3) - area_intersection
    #print(xi1, yi1, xi2, yi2)
    # Tính IoU
    iou = area_intersection / area_union if area_union > 0 else 0.0
    return iou


path = glob('./data/*.txt')
cnt = 0
average = 0
for filepath in path:
    cnt += 1
    filename = os.path.basename(filepath)
    filename = os.path.splitext(filename)[0]
  
    # Mở file và đọc từng dòng
    x1, y1, x2, y2, x3, y3, x3, y4, st = 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, ''
    with open('./data/' + filename + '.txt', 'r') as file:
        lines = file.readlines()
    for line in lines:
        numbers = line.split()

        # Lấy 8 số đầu tiên
        first_eight_numbers = numbers[:8]
    
        # Gán giá trị cho các biến
        x1, y1, x2, y2, x3, y3, x4, y4 = first_eight_numbers

    img = io.imread('./data/' + filename + '.jpg')
    boxes_np, confidences_np, index = yolo_predictions(img, net)
    x1 = int(x1)
    y1 = int(y1)
    x2 = int(x2)
    y2 = int(y2)
    x3 = int(x3)
    y3 = int(y3)
    x4 = int(x4)
    y4 = int(y4)
    box1 = [min(x1, x2), min(y2, y3), max(x1, x2), max(y2, y3)]
    box2 = [0, 0, 0, 0]
    for ind in index:
        x, y, w, h = boxes_np[ind]
        box2 = [(x-w/2), (y-h/2), (x+w/2), (y+h/2)]
    val = calculate_iou(box1, box2)
    average += val
print(average/cnt)