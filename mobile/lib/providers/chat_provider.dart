import 'package:flutter/foundation.dart';
import '../models/conversation.dart';
import '../models/chat_response.dart';
import '../models/message.dart';
import '../services/chat_service.dart';

enum ChatStatus {
  initial,
  loading,
  success,
  error,
}

class ChatProvider with ChangeNotifier {
  final ChatService _chatService;

  ChatProvider(this._chatService);

  // State variables
  ChatStatus _status = ChatStatus.initial;
  List<Conversation> _conversations = [];
  Conversation? _currentConversation;
  String? _errorMessage;
  bool _isTyping = false;
  Map<String, dynamic>? _overallEmotionalState;

  // Getters
  ChatStatus get status => _status;
  List<Conversation> get conversations => _conversations;
  Conversation? get currentConversation => _currentConversation;
  String? get errorMessage => _errorMessage;
  bool get isTyping => _isTyping;
  bool get hasConversations => _conversations.isNotEmpty;
  Map<String, dynamic>? get overallEmotionalState => _overallEmotionalState;

  // Load user conversations
  Future<bool> loadConversations() async {
    _status = ChatStatus.loading;
    _errorMessage = null;
    notifyListeners();

    try {
      _conversations = await _chatService.getConversations();
      _status = ChatStatus.success;
      notifyListeners();
      return true;
    } catch (e) {
      _status = ChatStatus.error;
      _errorMessage = _getErrorMessage(e);
      notifyListeners();
      return false;
    }
  }

  // Send message
  Future<ChatResponse?> sendMessage({
    required String message,
    String? conversationId,
  }) async {
    // Validate message
    final validationError = _chatService.validateMessage(message);
    if (validationError != null) {
      _status = ChatStatus.error;
      _errorMessage = validationError;
      notifyListeners();
      return null;
    }

    _status = ChatStatus.loading;
    _isTyping = true;
    _errorMessage = null;

    // Determine conversationId to send (avoid sending temporary IDs)
    String? conversationIdToSend = conversationId ?? _currentConversation?.id;
    if (conversationIdToSend != null && conversationIdToSend.startsWith('temp_')) {
      conversationIdToSend = null;
    }
    print('Sending message with conversationId: $conversationIdToSend');

    // Create user message for optimistic update
    final userMessage = Message(
      id: 'user_${DateTime.now().millisecondsSinceEpoch}',
      role: 'user',
      content: message,
      timestamp: DateTime.now(),
      conversationId: conversationIdToSend,
    );

    // Optimistic update: Add user message immediately
    if (_currentConversation != null) {
      final updatedMessages = List<Message>.from(_currentConversation!.messages ?? []);
      updatedMessages.add(userMessage);
      _currentConversation = _currentConversation!.copyWith(
        messages: updatedMessages,
        updatedAt: DateTime.now(),
      );
    } else {
      // Create temporary conversation with user message
      final tempId = 'temp_${DateTime.now().millisecondsSinceEpoch}';
      _currentConversation = Conversation(
        id: tempId,
        title: message.length > 50 ? '${message.substring(0, 50)}...' : message,
        createdAt: DateTime.now(),
        updatedAt: DateTime.now(),
        messages: [userMessage],
      );
    }
    notifyListeners();

    try {
      final response = await _chatService.sendMessage(
        message: message,
        conversationId: conversationIdToSend,
      );
      
      // Update overall emotional state from response
      print('ChatProvider: Received response with emotional state: ${response.overallEmotionalState}');
      if (response.overallEmotionalState != null) {
        _overallEmotionalState = response.overallEmotionalState;
        print('ChatProvider: Updated emotional state:');
        print('  - Overall mood: ${_overallEmotionalState?['overall_mood']}');
        print('  - Mood trend: ${_overallEmotionalState?['mood_trend']}');
        print('  - Summary: ${_overallEmotionalState?['emotional_summary']}');
        print('  - Support level: ${_overallEmotionalState?['support_level']}');
      } else {
        print('ChatProvider: WARNING - No emotional state in response!');
      }

      // Always load the full conversation from backend (authoritative source)
      // This ensures we have the correct conversation_id for subsequent messages
      try {
        print('ChatProvider: Loading conversation ${response.conversationId} from backend...');
        _currentConversation = await _chatService.getConversation(response.conversationId);
        print('ChatProvider: Loaded conversation ${response.conversationId} with ${_currentConversation?.messages?.length ?? 0} messages');
        
        // Check if messages were loaded
        if (_currentConversation?.messages != null && _currentConversation!.messages!.isNotEmpty) {
          print('ChatProvider: Messages in conversation:');
          for (var msg in _currentConversation!.messages!) {
            print('  - [${msg.role}] ID: ${msg.id}, Content: ${msg.content.length > 50 ? msg.content.substring(0, 50) : msg.content}...');
          }
        } else {
          // Messages are null or empty - use fallback
          print('ChatProvider: WARNING - Conversation loaded but messages list is null or empty! Using fallback.');
          throw Exception('No messages in conversation - using fallback');
        }
      } catch (e) {
        print('ChatProvider: ERROR loading conversation or messages empty: $e');
        print('ChatProvider: Using fallback to build conversation manually');
        
        // Fallback: build conversation with user message + AI response
        final existingMessages = List<Message>.from(_currentConversation?.messages ?? []);
        // Remove duplicate user message if exists
        existingMessages.removeWhere((m) => m.id == userMessage.id && m.role == 'user' && m.content == message);
        existingMessages.add(userMessage);
        existingMessages.add(response.message);

        _currentConversation = Conversation(
          id: response.conversationId,
          title: message.length > 50 ? '${message.substring(0, 50)}...' : message,
          createdAt: DateTime.now(),
          updatedAt: DateTime.now(),
          messages: existingMessages,
        );
        print('ChatProvider: Fallback conversation created with ${existingMessages.length} messages');
        for (var i = 0; i < existingMessages.length; i++) {
          final msg = existingMessages[i];
          print('  Fallback message [$i] ${msg.role}: ${msg.content.length > 50 ? msg.content.substring(0, 50) : msg.content}...');
        }
      }

      // Refresh conversations list
      await loadConversations();

      _status = ChatStatus.success;
      _isTyping = false;
      print('ChatProvider: Notifying listeners, current conversation has ${_currentConversation?.messages?.length ?? 0} messages');
      print('ChatProvider: Emotional state before notify: ${_overallEmotionalState != null ? "SET" : "NULL"}');
      if (_overallEmotionalState != null) {
        print('ChatProvider: Emotional state details: ${_overallEmotionalState!['overall_mood']} - ${_overallEmotionalState!['emotional_summary']}');
      }
      notifyListeners();
      print('ChatProvider: Listeners notified');
      return response;
    } catch (e) {
      _status = ChatStatus.error;
      _isTyping = false;
      _errorMessage = _getErrorMessage(e);
      notifyListeners();
      return null;
    }
  }

  // Load specific conversation
  Future<bool> loadConversation(String conversationId) async {
    _status = ChatStatus.loading;
    _errorMessage = null;
    notifyListeners();

    try {
      _currentConversation = await _chatService.getConversation(conversationId);
      _status = ChatStatus.success;
      notifyListeners();
      return true;
    } catch (e) {
      _status = ChatStatus.error;
      _errorMessage = _getErrorMessage(e);
      notifyListeners();
      return false;
    }
  }

  // Delete conversation
  Future<bool> deleteConversation(String conversationId) async {
    _status = ChatStatus.loading;
    notifyListeners();

    try {
      final success = await _chatService.deleteConversation(conversationId);

      if (success) {
        // Remove from conversations list
        _conversations.removeWhere((conv) => conv.id == conversationId);

        // Clear current conversation if it was deleted
        if (_currentConversation?.id == conversationId) {
          _currentConversation = null;
        }

        _status = ChatStatus.success;
      } else {
        _status = ChatStatus.error;
        _errorMessage = 'Failed to delete conversation';
      }

      notifyListeners();
      return success;
    } catch (e) {
      _status = ChatStatus.error;
      _errorMessage = _getErrorMessage(e);
      notifyListeners();
      return false;
    }
  }

  // Submit feedback
  Future<bool> submitFeedback({
    required String conversationId,
    required Map<String, dynamic> feedback,
  }) async {
    try {
      final success = await _chatService.submitFeedback(
        conversationId: conversationId,
        feedback: feedback,
      );
      return success;
    } catch (e) {
      _errorMessage = _getErrorMessage(e);
      notifyListeners();
      return false;
    }
  }

  // Start new conversation
  void startNewConversation() {
    _currentConversation = null;
    _errorMessage = null;
    notifyListeners();
  }

  // Get local suggestions (when offline or for fallback)
  List<String> getLocalSuggestions(String message) {
    return _chatService.getLocalSuggestions(message);
  }

  // Get typing indicators
  List<String> getTypingIndicators() {
    return _chatService.getTypingIndicators();
  }

  // Clear current conversation
  void clearCurrentConversation() {
    _currentConversation = null;
    notifyListeners();
  }

  // Clear error message
  void clearError() {
    _errorMessage = null;
    notifyListeners();
  }

  // Get conversation by ID from loaded conversations
  Conversation? getConversationById(String conversationId) {
    try {
      return _conversations.firstWhere((conv) => conv.id == conversationId);
    } catch (e) {
      return null;
    }
  }

  // Check if conversation exists
  bool conversationExists(String conversationId) {
    return _conversations.any((conv) => conv.id == conversationId);
  }

  // Sort conversations by updated date (most recent first)
  void sortConversations() {
    _conversations.sort((a, b) => b.updatedAt.compareTo(a.updatedAt));
    notifyListeners();
  }

  // Get user-friendly error message
  String _getErrorMessage(dynamic error) {
    if (error is ChatException) {
      return error.message;
    }

    if (error.toString().contains('SocketException')) {
      return 'Network connection error. Please check your internet connection.';
    }

    if (error.toString().contains('TimeoutException')) {
      return 'Request timeout. Please try again.';
    }

    return 'Chat service error. Please try again.';
  }

  // Add message to current conversation (for optimistic updates)
  void addMessageToCurrentConversation(Message message) {
    if (_currentConversation != null) {
      final updatedMessages = List<Message>.from(_currentConversation!.messages ?? []);
      updatedMessages.add(message);

      _currentConversation = _currentConversation!.copyWith(
        messages: updatedMessages,
        updatedAt: message.timestamp,
      );

      notifyListeners();
    }
  }

  // Update conversation in list
  void updateConversationInList(Conversation updatedConversation) {
    final index = _conversations.indexWhere((conv) => conv.id == updatedConversation.id);
    if (index != -1) {
      _conversations[index] = updatedConversation;
      sortConversations();
    }
  }
}