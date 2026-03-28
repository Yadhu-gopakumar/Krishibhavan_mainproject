from django.shortcuts import render
from django.contrib.auth.decorators import login_required
import json
import requests 
from django.http import JsonResponse

from .models import ChatMessage
from apps.farmer.models import Crop
from apps.farmer.models import FarmerPlot
from apps.officer.models import Notification
from apps.weather.models import WeatherHistory

FASTAPI_URL = "http://0.0.0.0:3000"

def detect_intent(message):
    message = message.lower()

    if any(word in message for word in ["ഹായ്","hello","hi","നമസ്കാരം"]):
        return "greeting"

    if any(word in message for word in ["കാലാവസ്ഥ","weather"]):
        return "weather"

    if any(word in message for word in ["കീട","spot","yellow","leaf","rust"]):
        return "disease"

    if any(word in message for word in ["വിള ശുപാർശ","recommend","എന്ത് വിള"]):
        return "crop_recommendation"

    if any(word in message for word in ["എന്റെ ഭൂമി","plot","survey"]):
        return "plot_details"

    if any(word in message for word in ["അറിയിപ്പുകൾ?","അറിയിപ്പ്","notification","officer"]):
        return "notifications"
    
    if any(word in message for word in ["വളം","fertilizer","fertiliser","nutrient"]):
        return "fertilizer_advice"

    return "unknown"


def predict_api_view(request):

    if request.method == "POST":
        data = json.loads(request.body)

        # Save USER diagnosis request
        ChatMessage.objects.create(
            user=request.user,
            role="user",
            message="രോഗനിർണയ ചോദ്യം"
        )
        latest = WeatherHistory.objects.first()
        data["temperature"] = latest.temp
        data["humidity"] = latest.humidity
        data["rainfall"] = latest.rainfall
       
        try:
            # Send to FastAPI
            response = requests.post(f"{FASTAPI_URL}/predict-disease", json=data)
            result = response.json()

            ChatMessage.objects.create(
                user=request.user,
                role="bot",
                message=f"""
                    🌿 രോഗം: {result['disease']}
                    📊 ആത്മവിശ്വാസം: {result['confidence']}%
                    🧪 വിഭാഗം: {result.get('category', '')}
                    ⚠ ഗുരുതരം: {result.get('severity', '')}

                    💊 നടപടി: {result['action']}
                    🛡 മുൻകരുതൽ: {result['precaution']}

                    🌱 ജൈവ പരിഹാരം: {result.get('organic_solution', '')}
                    🧴 രാസപരിഹാരം: {result.get('chemical_solution', '')}
                    """
            )
            return JsonResponse(result)
        except requests.exceptions.RequestException:
            return JsonResponse({"error": "FastAPI server is down"}, status=503)


@login_required
def chat_home(request):
    farmer_crops_qs = Crop.objects.filter(
        plot__farmer=request.user
    ).values_list("crop_name", flat=True)

    farmer_crops = list(set(farmer_crops_qs))  
    
    if request.method == "POST":
        user_message = request.POST.get('message', '').lower().strip()
        is_officer_query = request.POST.get('is_officer_query') == 'true'

        attachment = request.FILES.get('attachment')
        # 1. Save User Message and capture the object
        user_msg = ChatMessage.objects.create(
            user=request.user,
            role="user",
            message=user_message,
            is_to_officer=is_officer_query,
            file=attachment 
        )
        if is_officer_query:
            bot_response = "നിങ്ങളുടെ സന്ദേശം കൃഷി ഓഫീസർക്ക് കൈമാറി..."
            bot_msg = ChatMessage.objects.create(
                user=request.user, # Assign farmer to satisfy database
                role="bot", 
                message=bot_response
            )
            return render(request, "chatbot/partials/chat_message.html", {
                "user_msg": user_msg, 
                "bot_msg": bot_msg,
                "is_confirmation": True 
            })

        intent = detect_intent(user_message)

        if intent == "greeting":
            bot_response = "നമസ്കാരം! 🌾 എങ്ങനെ സഹായിക്കാം?"

        elif intent == "weather":
            weather = WeatherHistory.objects.first()
            if weather:
                bot_response = f"""
                    🌤 <strong>ഇന്നത്തെ കാലാവസ്ഥ വിശകലനം</strong><br><br>

                    💧 ഈർപ്പം: {weather.humidity}%<br>
                    🌡 താപനില: {weather.temp}°C<br>
                    🌧 മഴ: {weather.rainfall} mm<br><br>

                    📌 നിർദേശം:
                    നാളത്തെ ജലസേചന പദ്ധതി തയ്യാറാക്കാം 🌾
                    """
            else:
                bot_response = "കാലാവസ്ഥാ വിവരങ്ങൾ ഇപ്പോൾ ലഭ്യമല്ല."

        elif intent == "disease":
            # 1. Fetch current weather
            weather = WeatherHistory.objects.first()
            
            # 2. Detect the crop from user message (same logic used in fertilizer)
            detected_crop = "unknown"
            for crop in farmer_crops:
                if crop.lower() in user_message:
                    detected_crop = crop.lower()
                    break

            # 3. Parse data & symptoms exactly as the model expects
            input_data = {
                "Crop": detected_crop,
                "Temperature": float(weather.temp) if weather else 30.0,
                "Humidity": float(weather.humidity) if weather else 70.0,
                "Rainfall": float(weather.rainfall) if weather else 20.0,

                "Color": 1 if "മഞ്ഞ" in user_message else 0,
                "Uniform_Yellow": 1 if "പൂർണ്ണമായി" in user_message else 0,
                "Vein_Yellow": 1 if "ഞരമ്പ്" in user_message else 0,
                "Brown_Edges": 1 if "തവിട്ട്" in user_message else 0,
                "Spots": 1 if "പാട്" in user_message else 0,
                "Circular": 1 if "വൃത്ത" in user_message else 0,
                "Irregular": 1 if "ക്രമരഹിത" in user_message else 0,
                "Yellow_Halo": 1 if "വലയ" in user_message else 0,
                "Water_Soaked": 1 if "നനഞ്ഞ" in user_message else 0,
                "Curling": 1 if "ചുരുള്" in user_message else 0,
                "Mosaic": 1 if "മൊസൈക്" in user_message else 0,
                "Wilting": 1 if "വാട" in user_message else 0,
                "Powder": 1 if "പൊടി" in user_message else 0,
                "Rust": 1 if "തുരുമ്പ്" in user_message else 0,
                "Sticky": 1 if "ഒട്ടിപ്പിടി" in user_message else 0,
            }

            # 4. Call FastAPI
            try:
                response = requests.post(f"{FASTAPI_URL}/predict-disease", json=input_data,timeout=5)
                result = response.json()
                
                bot_response = f"""
                🌿 രോഗനിർണയം: {result.get('disease', 'അറിയില്ല')} 
                📊 ആത്മവിശ്വാസം: {result.get('confidence', 0)}%  
                🧪 വിഭാഗം: {result.get('category', '')}
                ⚠ ഗുരുതരം: {result.get('severity', '')}

                💊 നടപടി: {result.get('action', '')}
                🛡 മുൻകരുതൽ: {result.get('precaution', '')}

                🌱 ജൈവ പരിഹാരം: {result.get('organic_solution', '')}
                🧴 രാസപരിഹാരം: {result.get('chemical_solution', '')}
                """
            except requests.exceptions.RequestException:
                bot_response = "ക്ഷമിക്കണം, രോഗനിർണയ സെർവർ ഇപ്പോൾ ലഭ്യമല്ല. പിന്നീട് ശ്രമിക്കുക."

        elif intent == "crop_recommendation":
            weather = WeatherHistory.objects.first()
            if weather:
                weather_data = {
                    "temperature": float(weather.temp),
                    "humidity": float(weather.humidity),
                    "rainfall": float(weather.rainfall)
                }
                
                try:
                    # Call FastAPI
                    api_resp = requests.post(f"{FASTAPI_URL}/recommend-crop", json=weather_data)
                    result = api_resp.json()
                    
                    bot_response = f"""
                    🌤 നിലവിലെ കാലാവസ്ഥ വിശകലനം:
                    • ഈർപ്പം: {weather.humidity}%
                    • താപനില: {weather.temp}°C
                    • മഴ: {weather.rainfall} mm

                    {result.get('climate_note', '')}

                    🌱 ശുപാർശ ചെയ്യുന്ന വിളകൾ:
                    {", ".join(result.get('recommended_crops', []))}

                    {result.get('risk_note', '')}

                    📌 മികച്ച വിള തിരഞ്ഞെടുക്കാൻ മണ്ണ് പരിശോധന നിർബന്ധമാണ്.
                    """
                except requests.exceptions.RequestException:
                    bot_response = "ക്ഷമിക്കണം, വിള ശുപാർശ സെർവർ ഇപ്പോൾ ലഭ്യമല്ല."
            else:
                 bot_response = "കാലാവസ്ഥാ വിവരങ്ങൾ ഇപ്പോൾ ലഭ്യമല്ല."

        elif intent == "plot_details":
            plots = FarmerPlot.objects.filter(farmer=request.user)
            if plots.exists():
                response_text = "📍 നിങ്ങളുടെ ഭൂമി വിവരങ്ങൾ:<br><br>"
                for plot in plots:
                    response_text += f"""
                        Ward: {plot.ward_no}<br>
                        Survey: {plot.survey_number}<br>
                        Area: {plot.area} acre<br><br>
                        """
                bot_response = response_text
            else:
                bot_response = "നിങ്ങളുടെ ഭൂമിയുടെ വിവരങ്ങൾ കണ്ടെത്തിയില്ല."

        elif intent == "notifications":
            notices = Notification.objects.all().order_by("-created_at")[:5]

            if not notices:
                bot_response = "📭 ഇപ്പോൾ പുതിയ അറിയിപ്പുകൾ ഒന്നുമില്ല."
            else:
                response_text = "📢 <strong>നിങ്ങൾക്കായി ഏറ്റവും പുതിയ കാർഷിക അറിയിപ്പുകൾ:</strong><br><br>"
                for n in notices:
                    icon = "📌"
                    if "training" in n.title.lower() or "പരിശീലനം" in n.title:
                        icon = "🎓"
                    elif "camp" in n.title.lower():
                        icon = "🧪"
                    elif "scheme" in n.title.lower() or "pm" in n.title.lower():
                        icon = "🏛"

                    response_text += f"""
                    <div style="margin-bottom:10px;">
                    🔹 <strong>{n.title}</strong><br>
                    {icon} വിഭാഗം: {n.category if hasattr(n, 'category') else 'പൊതുവായ അറിയിപ്പ്'}<br>
                    📅 തീയതി: {n.created_at.strftime('%d-%m-%Y')}
                    </div>
                    """

                response_text += """
                <br>📌 കൂടുതൽ വിവരങ്ങൾക്ക്:
                <ul>
                    <li>കൃഷിഭവനുമായി ബന്ധപ്പെടുക</li>
                    <li>അറിയിപ്പ് വിഭാഗം സന്ദർശിക്കുക</li>
                </ul>
                """
                bot_response = response_text

        elif intent == "fertilizer_advice":
            detected_crop = None
            for crop in farmer_crops:
                if crop.lower() in user_message:
                    detected_crop = crop
                    break

            payload = {
                "detected_crop": detected_crop,
                "farmer_crops": farmer_crops
            }

            try:
                # Call FastAPI
                api_resp = requests.post(f"{FASTAPI_URL}/fertilizer-advice", json=payload,timeout=5)
                result = api_resp.json()
                
                advice_list = result.get("advice", [])
                
                if detected_crop and advice_list:
                    data = advice_list[0]['data']
                    bot_response = f"""
                    🌱 <strong>{detected_crop}</strong> വിളയ്ക്ക് വ്യക്തിഗത വള നിർദ്ദേശം:

                    • അടിസ്ഥാന വളം: {data['base']}
                    • ജൈവ പരിഹാരം: {data['organic']}
                    • വിദഗ്ധ നിർദേശം: {data['tip']}

                    📌 മണ്ണ് പരിശോധന നടത്തുന്നത് കൂടുതൽ കൃത്യത നൽകും.
                    """
                elif advice_list:
                    bot_response = "🌱 നിങ്ങളുടെ കൃഷിയിടത്തിലെ വിളകൾക്ക് വള നിർദ്ദേശം:<br><br>"
                    for item in advice_list:
                        data = item['data']
                        bot_response += f"""
                        🔹 <strong>{item['crop']}</strong><br>
                        • {data['base']}<br>
                        • {data['organic']}<br><br>
                        """
                    bot_response += "📌 മണ്ണ് പരിശോധന നിർബന്ധമായി പരിഗണിക്കുക."
                else:
                    bot_response = "🌱 ഈ വിളയ്ക്ക് പ്രത്യേക ഡാറ്റ ലഭ്യമല്ല. മണ്ണ് പരിശോധന അനുസരിച്ച് വളം നൽകുക."
            except requests.exceptions.RequestException:
                bot_response = "ക്ഷമിക്കണം, വളപ്രയോഗ നിർദ്ദേശങ്ങൾ ഇപ്പോൾ ലഭ്യമല്ല."

        else:
            bot_response = "ക്ഷമിക്കണം, കൂടുതൽ വിശദീകരിക്കുക 🌾"
        
        # Save Bot message
        # 2. Capture the BOT message object in a variable
        bot_msg = ChatMessage.objects.create(
                    user=request.user, 
                    role="bot", 
                    message=bot_response.strip()
                )

        return render(
            request,
            "chatbot/partials/chat_message.html",
            {
                "user_msg": user_msg, 
                "bot_msg": bot_msg    
            }
        )

    # Load chat history on GET
    messages = ChatMessage.objects.filter(user=request.user).only("role","message","file","created_at").order_by("-created_at")[:15]
    messages = list(messages)[::-1]
    return render(
        request,
        "chatbot/chatpage.html",
        {
            "farmer_crops": farmer_crops,
            "messages": messages
        }
    )