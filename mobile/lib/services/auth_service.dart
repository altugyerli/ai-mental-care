import 'dart:convert';
import 'package:shared_preferences/shared_preferences.dart';
import '../models/user.dart';
import 'api_service.dart';

class AuthService {
  static const String _tokenKey = 'auth_token';
  static const String _userKey = 'user_data';

  final ApiService _apiService;
  final SharedPreferences _prefs;

  AuthService(this._apiService, this._prefs);

  // Factory method to initialize with SharedPreferences
  static Future<AuthService> create(ApiService apiService) async {
    final prefs = await SharedPreferences.getInstance();
    return AuthService(apiService, prefs);
  }

  // Authentication status
  bool get isAuthenticated => _prefs.containsKey(_tokenKey);

  // Get stored token
  String? get token => _prefs.getString(_tokenKey);

  // Get stored user
  User? get user {
    final userJson = _prefs.getString(_userKey);
    if (userJson != null) {
      try {
        return User.fromJson(jsonDecode(userJson));
      } catch (e) {
        return null;
      }
    }
    return null;
  }

  // Register new user
  Future<User> register({
    required String username,
    required String email,
    required String password,
  }) async {
    try {
      final response = await _apiService.post('/auth/register', {
        'username': username,
        'email': email,
        'password': password,
      });

      return User.fromJson(response);
    } catch (e) {
      throw _handleAuthError(e);
    }
  }

  // Login user
  Future<Map<String, dynamic>> login({
    required String username,
    required String password,
  }) async {
    try {
      final response = await _apiService.postForm('/auth/token', {
        'username': username,
        'password': password,
      });

      final token = response['access_token'] as String;
      final tokenType = response['token_type'] as String;

      // Store token
      await _prefs.setString(_tokenKey, token);
      _apiService.setAuthToken(token);

      // Get user info
      final userData = await getCurrentUser();

      return {
        'token': token,
        'token_type': tokenType,
        'user': userData,
      };
    } catch (e) {
      throw _handleAuthError(e);
    }
  }

  // Get current user info
  Future<User> getCurrentUser() async {
    try {
      final response = await _apiService.get('/auth/me');
      final user = User.fromJson(response);

      // Cache user data
      await _prefs.setString(_userKey, jsonEncode(user.toJson()));

      return user;
    } catch (e) {
      throw _handleAuthError(e);
    }
  }

  // Logout user
  Future<void> logout() async {
    try {
      // Clear stored data
      await _prefs.remove(_tokenKey);
      await _prefs.remove(_userKey);
      _apiService.clearAuthToken();
    } catch (e) {
      // Even if clearing fails, we should clear the token
      _apiService.clearAuthToken();
      rethrow;
    }
  }

  // Refresh user data
  Future<User> refreshUser() async {
    return await getCurrentUser();
  }

  // Update user profile (if API supports it)
  Future<User> updateProfile({
    String? username,
    String? email,
  }) async {
    try {
      final updateData = <String, dynamic>{};
      if (username != null) updateData['username'] = username;
      if (email != null) updateData['email'] = email;

      final response = await _apiService.put('/auth/profile', updateData);
      final updatedUser = User.fromJson(response);

      // Update cached user data
      await _prefs.setString(_userKey, jsonEncode(updatedUser.toJson()));

      return updatedUser;
    } catch (e) {
      throw _handleAuthError(e);
    }
  }

  // Check if token is still valid
  Future<bool> validateToken() async {
    if (!isAuthenticated) return false;

    try {
      await getCurrentUser();
      return true;
    } catch (e) {
      // If validation fails, clear stored data
      await logout();
      return false;
    }
  }

  // Handle authentication errors
  Exception _handleAuthError(dynamic error) {
    if (error is ApiException) {
      switch (error.statusCode) {
        case 401:
          return AuthException('Invalid credentials. Please check your username and password.');
        case 403:
          return AuthException('Account is disabled or access is forbidden.');
        case 422:
          return AuthException('Invalid input data. Please check your information.');
        case 409:
          return AuthException('User already exists with this username or email.');
        default:
          return AuthException(error.message);
      }
    }

    return AuthException('Authentication failed. Please try again.');
  }
}

// Custom authentication exception
class AuthException implements Exception {
  final String message;

  AuthException(this.message);

  @override
  String toString() {
    return 'AuthException: $message';
  }
}


