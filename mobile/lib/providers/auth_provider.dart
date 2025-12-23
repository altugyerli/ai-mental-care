import 'package:flutter/foundation.dart';
import '../models/user.dart';
import '../services/auth_service.dart';
import '../services/api_service.dart';

enum AuthStatus {
  initial,
  authenticated,
  unauthenticated,
  loading,
  error,
}

class AuthProvider with ChangeNotifier {
  final AuthService _authService;
  final ApiService _apiService;

  AuthStatus _status = AuthStatus.initial;
  User? _user;
  String? _errorMessage;

  AuthProvider(this._authService, this._apiService) {
    // Check if user is already logged in
    _checkAuthStatus();
  }

  // Factory method to create AuthProvider with AuthService
  static Future<AuthProvider> create(ApiService apiService) async {
    final authService = await AuthService.create(apiService);
    return AuthProvider(authService, apiService);
  }

  // Getters
  AuthStatus get status => _status;
  User? get user => _user;
  String? get errorMessage => _errorMessage;
  bool get isAuthenticated => _status == AuthStatus.authenticated;
  bool get isLoading => _status == AuthStatus.loading;

  // Initialize auth status
  Future<void> _checkAuthStatus() async {
    if (_authService.isAuthenticated) {
      _status = AuthStatus.loading;
      notifyListeners();

      try {
        // Validate token and get user info
        final isValid = await _authService.validateToken();
        if (isValid) {
          _user = _authService.user;
          _status = AuthStatus.authenticated;
        } else {
          _status = AuthStatus.unauthenticated;
        }
      } catch (e) {
        _status = AuthStatus.unauthenticated;
        _errorMessage = 'Session expired. Please log in again.';
      }
    } else {
      _status = AuthStatus.unauthenticated;
    }
    notifyListeners();
  }

  // Register new user
  Future<bool> register({
    required String username,
    required String email,
    required String password,
  }) async {
    _status = AuthStatus.loading;
    _errorMessage = null;
    notifyListeners();

    try {
      final user = await _authService.register(
        username: username,
        email: email,
        password: password,
      );

      // Auto-login after successful registration
      await login(username: username, password: password);
      return true;
    } catch (e) {
      _status = AuthStatus.error;
      _errorMessage = _getErrorMessage(e);
      notifyListeners();
      return false;
    }
  }

  // Login user
  Future<bool> login({
    required String username,
    required String password,
  }) async {
    _status = AuthStatus.loading;
    _errorMessage = null;
    notifyListeners();

    try {
      final result = await _authService.login(
        username: username,
        password: password,
      );

      _user = result['user'] as User;
      _status = AuthStatus.authenticated;
      notifyListeners();
      return true;
    } catch (e) {
      _status = AuthStatus.unauthenticated;
      _errorMessage = _getErrorMessage(e);
      notifyListeners();
      return false;
    }
  }

  // Logout user
  Future<void> logout() async {
    _status = AuthStatus.loading;
    notifyListeners();

    try {
      await _authService.logout();
      _user = null;
      _status = AuthStatus.unauthenticated;
      _errorMessage = null;
    } catch (e) {
      // Even if logout fails on server, clear local data
      _user = null;
      _status = AuthStatus.unauthenticated;
      _errorMessage = 'Logout completed with warnings';
    }

    notifyListeners();
  }

  // Refresh user data
  Future<bool> refreshUser() async {
    if (!isAuthenticated) return false;

    try {
      _user = await _authService.refreshUser();
      notifyListeners();
      return true;
    } catch (e) {
      _errorMessage = _getErrorMessage(e);
      notifyListeners();
      return false;
    }
  }

  // Update user profile
  Future<bool> updateProfile({
    String? username,
    String? email,
  }) async {
    if (!isAuthenticated) return false;

    _status = AuthStatus.loading;
    notifyListeners();

    try {
      _user = await _authService.updateProfile(
        username: username,
        email: email,
      );
      _status = AuthStatus.authenticated;
      notifyListeners();
      return true;
    } catch (e) {
      _status = AuthStatus.authenticated; // Stay authenticated
      _errorMessage = _getErrorMessage(e);
      notifyListeners();
      return false;
    }
  }

  // Clear error message
  void clearError() {
    _errorMessage = null;
    notifyListeners();
  }

  // Get user-friendly error message
  String _getErrorMessage(dynamic error) {
    if (error is AuthException) {
      return error.message;
    }

    if (error.toString().contains('SocketException')) {
      return 'Network connection error. Please check your internet connection.';
    }

    if (error.toString().contains('TimeoutException')) {
      return 'Request timeout. Please try again.';
    }

    return 'An unexpected error occurred. Please try again.';
  }

  // Retry authentication check
  Future<void> retryAuthCheck() async {
    await _checkAuthStatus();
  }
}


