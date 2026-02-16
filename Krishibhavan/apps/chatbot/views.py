
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
import json
from django.http import JsonResponse
from apps.chatbot.ml_util import predict_disease
from .models import ChatMessage
from apps.farmer.models import Crop
from apps.farmer.models import FarmerPlot
from apps.officer.models import Notification
from apps.weather.models import WeatherHistory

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
       
        result = predict_disease(data)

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




@login_required
def chat_home(request):

    farmer_crops_qs = Crop.objects.filter(
        plot__farmer=request.user
    ).values_list("crop_name", flat=True)

    farmer_crops = list(set(farmer_crops_qs))  
    
    if request.method == "POST":
        user_message = request.POST.get('message', '').lower().strip()

        # Save user message
        ChatMessage.objects.create(
            user=request.user,
            role="user",
            message=user_message
        )
        intent = detect_intent(user_message)

        greetings = {"hi","hello","hey","good morning","good afternoon","good evening","good night","ഹായ്","ഹലോ","നമസ്കാരം"}

        if intent == "greeting":
            bot_response = "നമസ്കാരം! 🌾 എങ്ങനെ സഹായിക്കാം?"

        elif intent == "weather":
            weather =  WeatherHistory.objects.first()
       
            bot_response = f"""
                🌤 <strong>ഇന്നത്തെ കാലാവസ്ഥ വിശകലനം</strong><br><br>

                💧 ഈർപ്പം: {weather.humidity}%<br>
                🌡 താപനില: {weather.temp}°C<br>
                🌧 മഴ: {weather.rainfall} mm<br><br>

                📌 നിർദേശം:
                നാളത്തെ ജലസേചന പദ്ധതി തയ്യാറാക്കാം 🌾
                """


        elif intent == "disease":
            weather =  WeatherHistory.objects.first()

            input_data = {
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


            result = predict_disease(input_data)

            bot_response = f"""
            🌿 രോഗനിർണയം: {result['disease']} 
            📊 ആത്മവിശ്വാസം: {result['confidence']}%  
            🧪 വിഭാഗം: {result.get('category', '')}
            ⚠ ഗുരുതരം: {result.get('severity', '')}

            💊 നടപടി: {result['action']}
            🛡 മുൻകരുതൽ: {result['precaution']}

            🌱 ജൈവ പരിഹാരം: {result.get('organic_solution', '')}
            🧴 രാസപരിഹാരം: {result.get('chemical_solution', '')}
            """

        elif intent == "crop_recommendation":

            weather =  WeatherHistory.objects.first()

            humidity = weather.humidity
            temperature = weather.temp
            rainfall = weather.rainfall

            recommended_crops = []
            risk_note = ""
            climate_note = ""

            # 🌧 High Rainfall Crops
            if rainfall > 50:
                recommended_crops.extend(["വാഴ", "മഞ്ഞൾ", "ഇഞ്ചി"])
                climate_note += "🌧 പ്രദേശത്ത് മഴ കൂടുതലാണ്.\n"

            # 💧 High Humidity Crops
            if humidity > 85:
                recommended_crops.extend(["കുരുമുളക്", "കാപ്പി", "ഏലക്ക"])
                risk_note += "⚠ ഫംഗസ് രോഗ സാധ്യത കൂടുതലാണ്.\n"

            # ☀ Moderate Temperature
            if 25 <= temperature <= 32:
                recommended_crops.extend(["തക്കാളി", "മുളക്", "വെണ്ട"])
                climate_note += "🌤 താപനില പച്ചക്കറി കൃഷിക്ക് അനുയോജ്യം.\n"

            # 🌡 Low Rainfall Condition
            if rainfall < 20:
                recommended_crops.extend(["മരച്ചീനി", "പയർ"])
                climate_note += "🌡 വരണ്ട കാലാവസ്ഥ. കുറവ് ജലാവശ്യ വിളകൾ അനുയോജ്യം.\n"

            # Remove duplicates
            recommended_crops = list(set(recommended_crops))

            if not recommended_crops:
                recommended_crops = ["തക്കാളി", "മുളക്"]
                climate_note += "📌 സാധാരണ കാലാവസ്ഥ. സാധാരണ പച്ചക്കറി വിളകൾ അനുയോജ്യം.\n"

            bot_response = f"""
                🌤 നിലവിലെ കാലാവസ്ഥ വിശകലനം:

                • ഈർപ്പം: {humidity}%
                • താപനില: {temperature}°C
                • മഴ: {rainfall} mm

                {climate_note}

                🌱 ശുപാർശ ചെയ്യുന്ന വിളകൾ:
                {", ".join(recommended_crops)}

                {risk_note}

                📌 മികച്ച വിള തിരഞ്ഞെടുക്കാൻ മണ്ണ് പരിശോധന നിർബന്ധമാണ്.
                """

        elif intent == "plot_details":
            plots = FarmerPlot.objects.filter(farmer=request.user)

            response_text = "📍 നിങ്ങളുടെ ഭൂമി വിവരങ്ങൾ:<br><br>"

            for plot in plots:
                response_text += f"""
                    Ward: {plot.ward_no}<br>
                    Survey: {plot.survey_number}<br>
                    Area: {plot.area} acre<br><br>
                    """

            bot_response = response_text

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

            fertilizer_data = {
                "banana": {
                    "base": "NPK 20:20:20",
                    "organic": "കമ്പോസ്റ്റ് / വേർമി കമ്പോസ്റ്റ്",
                    "tip": "മാസത്തിൽ 2 പ്രാവശ്യം വിഭജിച്ച് നൽകുക"
                },
                "tomato": {
                    "base": "NPK 19:19:19",
                    "organic": "വേർമി കമ്പോസ്റ്റ്",
                    "tip": "പുഷ്പഘട്ടത്തിൽ പൊട്ടാഷ് വർദ്ധിപ്പിക്കുക"
                },
                "chilli": {
                    "base": "യൂറിയ ചെറിയ അളവിൽ",
                    "organic": "പഞ്ചഗവ്യം സ്പ്രേ",
                    "tip": "വളർച്ചക്കാലത്ത് മൈക്രോ ന്യൂട്രിയന്റ്സ് നൽകുക"
                },
                "turmeric": {
                    "base": "നൈട്രജൻ സമൃദ്ധമായ വളം",
                    "organic": "കമ്പോസ്റ്റ് + ജൈവവളം",
                    "tip": "മഴക്കാലത്ത് അധിക വെള്ളക്കെട്ട് ഒഴിവാക്കുക"
                },
                "ginger": {
                    "base": "പൊട്ടാഷ് സമൃദ്ധമായ NPK",
                    "organic": "വേർമി കമ്പോസ്റ്റ്",
                    "tip": "ട്രൈകോഡെർമ ചേർക്കുന്നത് നല്ലതാണ്"
                },
                "coconut": {
                    "base": "NPK 15:15:15 + മഗ്നീഷ്യം സൾഫേറ്റ്",
                    "organic": "ചാണകം, പച്ചില വളം, ഉപ്പ്",
                    "tip": "തടമെടുത്ത് മഴക്കാലത്തിന്റെ തുടക്കത്തിൽ നൽകുക"
                },
                "black_pepper": {
                    "base": "NPK 10:10:10",
                    "organic": "വേപ്പിൻ പിണ്ണാക്ക് + കമ്പോസ്റ്റ്",
                    "tip": "പുതുമഴ ലഭിക്കുമ്പോൾ വളം നൽകുന്നത് ഉത്തമം"
                },
                "rubber": {
                    "base": "NPK 10:10:10 അല്ലെങ്കിൽ 12:12:12",
                    "organic": "ജൈവവള മിശ്രിതം",
                    "tip": "ഇലകൊഴിച്ചിലിന് ശേഷം പുതിയ തളിരില വരുമ്പോൾ നൽകുക"
                },
                "okra": { # വെണ്ട
                    "base": "യൂറിയ + പൊട്ടാഷ് മിശ്രിതം",
                    "organic": "കടലപ്പിണ്ണാക്ക് ലായനി",
                    "tip": "കായ് ഫലം തുടങ്ങുമ്പോൾ വളപ്രയോഗം വർദ്ധിപ്പിക്കുക"
                },
                "brinjal": { # വഴുതന
                    "base": "NPK 17:17:17",
                    "organic": "കോഴി വളം അല്ലെങ്കിൽ ചാണകപ്പൊടി",
                    "tip": "ചെടി നട്ട് 30 ദിവസത്തിന് ശേഷം ആദ്യ വളം നൽകുക"
                },
                "bitter_gourd": { # പാവൽ
                    "base": "NPK 15:15:15",
                    "organic": "പച്ചില വളം + ജൈവസ്ലറി",
                    "tip": "പന്തലിൽ കയറുന്നത് വരെ നൈട്രജൻ വളം നൽകുക"
                },
                "arecanut": { # കവുങ്ങ്
                    "base": "NPK 14:14:14",
                    "organic": "കമ്പോസ്റ്റ് + ചാരം",
                    "tip": "മഞ്ഞളിപ്പ് ഒഴിവാക്കാൻ സൂക്ഷ്മ മൂലകങ്ങൾ നൽകുക"
                }
            }

            # 🎯 If crop mentioned → show single crop advice
            if detected_crop:
                data = fertilizer_data.get(detected_crop.lower())

                if data:
                    bot_response = f"""
                    🌱 <strong>{detected_crop}</strong> വിളയ്ക്ക് വ്യക്തിഗത വള നിർദ്ദേശം:

                    • അടിസ്ഥാന വളം: {data['base']}
                    • ജൈവ പരിഹാരം: {data['organic']}
                    • വിദഗ്ധ നിർദേശം: {data['tip']}

                    📌 മണ്ണ് പരിശോധന നടത്തുന്നത് കൂടുതൽ കൃത്യത നൽകും.
                    """
                else:
                    bot_response = "🌱 ഈ വിളയ്ക്ക് പ്രത്യേക ഡാറ്റ ലഭ്യമല്ല. മണ്ണ് പരിശോധന അനുസരിച്ച് വളം നൽകുക."

            # 🌾 If not mentioned → auto show all farmer crops
            else:
                response = "🌱 നിങ്ങളുടെ കൃഷിയിടത്തിലെ വിളകൾക്ക് വള നിർദ്ദേശം:<br><br>"

                for crop in farmer_crops:
                    data = fertilizer_data.get(crop.lower())
                    if data:
                        response += f"""
                        🔹 <strong>{crop}</strong><br>
                        • {data['base']}<br>
                        • {data['organic']}<br><br>
                        """

                response += "📌 മണ്ണ് പരിശോധന നിർബന്ധമായി പരിഗണിക്കുക."

                bot_response = response


        else:
            bot_response = "ക്ഷമിക്കണം, കൂടുതൽ വിശദീകരിക്കുക 🌾"
        
        ChatMessage.objects.create(
            user=request.user,
            role="bot",
            message=bot_response.strip()
        )

        return render(
            request,
            "chatbot/partials/chat_message.html",
            {
                "user_message": user_message,
                "bot_response": bot_response
            }
        )
    # Load chat history on GET
    messages = ChatMessage.objects.filter(user=request.user).order_by("created_at")

    return render(
        request,
        "chatbot/chatpage.html",
        {
            "farmer_crops": farmer_crops,
            "messages": messages
        }
    )