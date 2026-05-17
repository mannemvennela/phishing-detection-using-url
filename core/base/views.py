import numpy as np
import pickle
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .feature import FeatureExtraction
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json

file = open("base/model.pkl", "rb")
model = pickle.load(file)
file.close()

def home(request):
    return render(request, 'index.html')

@csrf_exempt
def predict(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            url = data.get('url', '')
            
            if not url:
                return JsonResponse({'error': 'URL is required'}, status=400)
            
            obj = FeatureExtraction(url)
            x = []
            x.append(obj.getFeaturesList())
            y_pred = model.predict(x)[0]
            y_pro_phishing = model.predict_proba(x)[0, 0]
            y_pro_non_phishing = model.predict_proba(x)[0, 1]
            
            if y_pred == 1:
                result = "SAFE"
                prob = y_pro_non_phishing * 100
            else:
                result = "PHISHING"
                prob = y_pro_phishing * 100
                
            return JsonResponse({'result': result, 'probability': round(prob, 2)})
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Only POST requests are allowed'}, status=405) 
