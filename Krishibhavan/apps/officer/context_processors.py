from apps.chatbot.models import ChatMessage

def query_count(request):
    """
    Makes the count of unreplied farmer queries available 
    globally to all templates (for the sidebar notification dot).
    """
    if request.user.is_authenticated and hasattr(request.user, 'role') and request.user.role == 'officer':
        count = ChatMessage.objects.filter(is_to_officer=True, is_replied=False).count()
        return {'unread_queries_count': count}
    return {'unread_queries_count': 0}