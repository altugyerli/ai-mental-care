import '../models/conversation.dart';
import '../models/chat_response.dart';
import 'api_service.dart';

class ChatService {
  final ApiService _apiService;

  ChatService(this._apiService);

  // Send chat message
  Future<ChatResponse> sendMessage({
    required String message,
    String? conversationId,
  }) async {
    try {
      final requestData = {
        'message': message,
        if (conversationId != null) 'conversation_id': conversationId,
      };
      print('ChatService: Sending message with conversationId: $conversationId');

      final response = await _apiService.post('/chat/', requestData);
      
      // Debug: Print full response for troubleshooting
      print('ChatService: ===== FULL RESPONSE =====');
      print('ChatService: Response keys: ${response.keys.toList()}');
      print('ChatService: conversation_id value: ${response['conversation_id']}');
      print('ChatService: conversation_id type: ${response['conversation_id']?.runtimeType}');
      print('ChatService: overall_emotional_state value: ${response['overall_emotional_state']}');
      print('ChatService: overall_emotional_state type: ${response['overall_emotional_state']?.runtimeType}');
      print('ChatService: message value: ${response['message']}');
      if (response['message'] != null && response['message'] is Map) {
        final msg = response['message'] as Map;
        print('ChatService: message keys: ${msg.keys.toList()}');
        print('ChatService: message.id: ${msg['id']}');
        print('ChatService: message.conversation_id: ${msg['conversation_id']}');
      }
      print('ChatService: ===== END RESPONSE =====');
      
      final chatResponse = ChatResponse.fromJson(response);
      print('ChatService: Parsed ChatResponse - conversationId: ${chatResponse.conversationId}, message role: ${chatResponse.message.role}, content length: ${chatResponse.message.content.length}');
      print('ChatService: ChatResponse has emotional state: ${chatResponse.overallEmotionalState != null}');
      if (chatResponse.overallEmotionalState != null) {
        print('ChatService: Emotional state in ChatResponse: ${chatResponse.overallEmotionalState}');
      }
      return chatResponse;
    } catch (e, stackTrace) {
      print('ChatService: Error sending message: $e');
      print('ChatService: Stack trace: $stackTrace');
      throw _handleChatError(e);
    }
  }

  // Get user conversations
  Future<List<Conversation>> getConversations() async {
    try {
      final response = await _apiService.getList('/chat/conversations');
      return response.map((conv) => Conversation.fromJson(conv as Map<String, dynamic>)).toList();
    } catch (e) {
      throw _handleChatError(e);
    }
  }

  // Get specific conversation with messages
  Future<Conversation> getConversation(String conversationId) async {
    try {
      print('ChatService: Fetching conversation $conversationId...');
      final response = await _apiService.get('/chat/conversations/$conversationId');
      print('ChatService: Received response: ${response.toString().substring(0, response.toString().length > 200 ? 200 : response.toString().length)}...');
      final conversation = Conversation.fromJson(response);
      print('ChatService: Parsed conversation with ${conversation.messages?.length ?? 0} messages');
      return conversation;
    } catch (e) {
      print('ChatService: Error fetching conversation: $e');
      throw _handleChatError(e);
    }
  }

  // Delete conversation
  Future<bool> deleteConversation(String conversationId) async {
    try {
      await _apiService.delete('/chat/conversations/$conversationId');
      return true;
    } catch (e) {
      throw _handleChatError(e);
    }
  }

  // Submit feedback for a conversation
  Future<bool> submitFeedback({
    required String conversationId,
    required Map<String, dynamic> feedback,
  }) async {
    try {
      await _apiService.post('/chat/conversations/$conversationId/feedback', feedback);
      return true;
    } catch (e) {
      throw _handleChatError(e);
    }
  }

  // Get conversation suggestions based on message
  List<String> getLocalSuggestions(String message) {
    // Local suggestions as fallback when API is not available
    final messageLower = message.toLowerCase();

    if (messageLower.contains('stress') || messageLower.contains('anxious')) {
      return [
        'Would you like to try a simple breathing exercise?',
        'What activities usually help you feel more relaxed?',
        'Have you tried talking to someone you trust about this?'
      ];
    } else if (messageLower.contains('sad') || messageLower.contains('depressed')) {
      return [
        'What are some things that usually make you feel better?',
        'Would you like some suggestions for self-care activities?',
        'Have you been getting enough sleep and exercise?'
      ];
    } else if (messageLower.contains('angry') || messageLower.contains('frustrated')) {
      return [
        'What triggered these feelings?',
        'Would you like some techniques to help manage anger?',
        'Sometimes writing down our thoughts can help clarify them'
      ];
    } else {
      return [
        'How are you feeling right now?',
        'What\'s been on your mind lately?',
        'Is there anything specific you\'d like to talk about?'
      ];
    }
  }

  // Get typing indicators or status messages
  List<String> getTypingIndicators() {
    return [
      'AI is thinking...',
      'Analyzing your message...',
      'Preparing a thoughtful response...',
    ];
  }

  // Handle chat-related errors
  Exception _handleChatError(dynamic error) {
    if (error is ApiException) {
      switch (error.statusCode) {
        case 400:
          return ChatException('Invalid message format. Please try again.');
        case 401:
          return ChatException('Authentication required. Please log in again.');
        case 403:
          return ChatException('Access denied to this conversation.');
        case 404:
          return ChatException('Conversation not found.');
        case 429:
          return ChatException('Too many requests. Please wait a moment.');
        case 500:
          return ChatException('Server error. Please try again later.');
        default:
          return ChatException(error.message);
      }
    }

    // Network errors
    if (error.toString().contains('SocketException') ||
        error.toString().contains('Connection refused')) {
      return ChatException('Network connection error. Please check your internet connection.');
    }

    // Timeout errors
    if (error.toString().contains('TimeoutException')) {
      return ChatException('Request timeout. Please try again.');
    }

    return ChatException('Chat service error. Please try again.');
  }

  // Validate message before sending
  String? validateMessage(String message) {
    if (message.trim().isEmpty) {
      return 'Message cannot be empty.';
    }

    if (message.length > 2000) {
      return 'Message is too long. Please keep it under 2000 characters.';
    }

    // Check for potentially harmful content (basic check)
    final harmfulPatterns = [
      r'\b(suicide|kill myself|end it all)\b',
      r'\b(harm myself|hurt myself)\b',
    ];

    for (final pattern in harmfulPatterns) {
      if (RegExp(pattern, caseSensitive: false).hasMatch(message)) {
        return 'If you\'re in crisis, please contact emergency services or a crisis hotline immediately.';
      }
    }

    return null; // Valid message
  }
}

// Custom chat exception
class ChatException implements Exception {
  final String message;

  ChatException(this.message);

  @override
  String toString() {
    return 'ChatException: $message';
  }
}


