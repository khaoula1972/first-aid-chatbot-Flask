from flask import Flask, render_template, request, jsonify
from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
import torch
import os
from dotenv import load_dotenv
import logging

# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Charger les variables d'environnement
load_dotenv()

app = Flask(__name__)

# Initialiser les modèles
classifier = None
chat_model = None

def load_models():
    """Charger les modèles au démarrage"""
    global classifier, chat_model
    
    try:
        logger.info("Chargement du classifieur...")
        # Charger le classifieur
        classifier = pipeline(
            "text-classification",
            model="imaneumabderahmane/Arabertv02-classifier-FA",
            tokenizer="imaneumabderahmane/Arabertv02-classifier-FA"
        )
        logger.info("✅ Classifieur chargé avec succès")
        
    except Exception as e:
        logger.error(f"❌ Erreur chargement classifieur: {e}")
        classifier = None
    
    try:
        logger.info("Chargement du modèle de chat...")
        # Pour Jais, on utilise un pipeline de génération de texte
        chat_model = pipeline(
            "text-generation",
            model="inceptionai/jais-adapted-7b-chat",
            tokenizer="inceptionai/jais-adapted-7b-chat",
            torch_dtype=torch.float16,
            device_map="auto" if torch.cuda.is_available() else None,
            max_length=500
        )
        logger.info("✅ Modèle de chat chargé avec succès")
        
    except Exception as e:
        logger.error(f"❌ Erreur chargement modèle chat: {e}")
        chat_model = None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/classify', methods=['POST'])
def classify_query():
    """Classifier si la requête est une question de premiers secours"""
    try:
        data = request.get_json()
        query = data.get('query', '').strip()
        
        if not query:
            return jsonify({'error': 'Query is required'}), 400
        
        logger.info(f"Classification de la requête: {query}")
        
        if classifier is None:
            return jsonify({'error': 'Classifier not loaded'}), 500
        
        # Faire la prédiction
        result = classifier(query)
        logger.info(f"Résultat classification: {result}")
        
        # LABEL_1 = premiers secours, LABEL_0 = non
        is_first_aid = result[0]['label'] == 'LABEL_1'
        confidence = result[0]['score']
        
        return jsonify({
            'isFirstAid': is_first_aid,
            'confidence': confidence,
            'rawData': result
        })
        
    except Exception as e:
        logger.error(f"Erreur classification: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/chat', methods=['POST'])
def chat_response():
    """Générer une réponse pour les questions de premiers secours"""
    try:
        data = request.get_json()
        query = data.get('query', '').strip()
        
        if not query:
            return jsonify({'error': 'Query is required'}), 400
        
        logger.info(f"Génération de réponse pour: {query}")
        
        if chat_model is None:
            return jsonify({'error': 'Chat model not loaded'}), 500
        
        # Prompt formaté comme spécifié
        prompt = f"""### Instruction:
اسمك "جيس" وسميت على اسم جبل جيس، أعلى جبل في الإمارات. تم بناؤك بواسطة Inception في الإمارات.
أنت مساعد طبي محترف متخصص في الإسعافات الأولية.
مهمتك هي تقديم نصائح إسعافات أولية دقيقة، واضحة، وآمنة، بلغة عربية مفهومة وسهلة.
اقرأ سؤال المستخدم بعناية، ثم قدّم نصيحة الإسعافات الأولية المناسبة بناءً على الحالة المطروحة.
اتّبع تنسيق المحادثة التالي بدقة بين [|Human|] و [|AI|]، ولا تضف أي معلومات إضافية غير مرتبطة بالسؤال.

---

### Input:
[|Human|] أصابتني ضربة في عظمة حاجبي الأيسر، ووجد انتفاخ بسيط، وضعت كمادات باردة. ماذا ينبغي أن أفعل أيضًا؟
[|AI|]
### Response :
استمر في وضع الكمادات الباردة لعدة دقائق عدة مرات في اليوم، مع مراقبة المنطقة لأي علامات تورم أو تغير في اللون أو ألم متزايد. إذا ظهرت أعراض غير طبيعية، يُنصح بمراجعة الطبيب للاطمئنان.

---

### Input:
[|Human|] حدث نزيف داخلي في المخ أدى إلى عدم حركة في الساق اليسرى، وأيضاً خرف وهلوسة. هل هذا زهايمر أم شيء آخر؟ مع العلم أنه حدث جلطات ونزيف في المخ.
[|AI|]
### Response :
هذه الحالة تتطلب تقييمًا طبيًا عاجلًا من قبل طبيب مختص في الأعصاب. يُنصح بإجراء أشعة رنين مغناطيسي على المخ، وإجراء اختبارات الذاكرة والحالة العقلية لتحديد السبب بدقة ووصف العلاج المناسب.

---

### Input:
[|Human|] كيف تتعامل مع شخص يعاني من نوبة صرع في حالته الطبيعية؟
[|AI|]
### Response :
أبعد الشخص عن أي أدوات حادة أو أماكن خطرة، ولا تحاول تقييد حركاته. ضع شيئًا ناعمًا تحت رأسه، ولا تضع شيئًا في فمه. بعد انتهاء النوبة، ضعه على جانبه وافتح مجرى التنفس، وراقبه حتى يعود إلى وعيه. إذا استمرت النوبة أكثر من 5 دقائق، اتصل بالإسعاف فورًا.

---

### Input:
[|Human|] {query}
[|AI|]
### Response :"""
        
        # Générer la réponse
        response = chat_model(
            prompt,
            max_new_tokens=500,
            temperature=0.7,
            do_sample=True,
            return_full_text=False
        )
        
        generated_text = response[0]['generated_text']
        logger.info(f"Réponse générée: {generated_text}")
        
        # Nettoyer la réponse
        clean_response = clean_llm_response(generated_text)
        
        return jsonify({
            'response': clean_response,
            'rawData': response
        })
        
    except Exception as e:
        logger.error(f"Erreur génération: {e}")
        return jsonify({'error': str(e)}), 500

def clean_llm_response(text):
    """Nettoyer la réponse du LLM"""
    # Extraire seulement la partie après "### Response :"
    if "### Response :" in text:
        return text.split("### Response :")[1].strip()
    
    # Si le format n'est pas reconnu, retourner le texte original
    return text.strip()

@app.route('/health')
def health_check():
    """Endpoint de santé"""
    return jsonify({
        'status': 'healthy',
        'classifier_loaded': classifier is not None,
        'chat_model_loaded': chat_model is not None
    })

if __name__ == '__main__':
    logger.info("Démarrage de l'application...")
    load_models()
    app.run(host='0.0.0.0', port=5000, debug=True)
