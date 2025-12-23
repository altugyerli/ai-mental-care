import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:flutter_dotenv/flutter_dotenv.dart';
import 'providers/auth_provider.dart';
import 'providers/chat_provider.dart';
import 'providers/report_provider.dart';
import 'providers/mood_provider.dart';
import 'services/api_service.dart';
import 'services/chat_service.dart';
import 'screens/auth/login_screen.dart';
import 'screens/chat/chat_screen.dart';
import 'screens/conversation/conversation_list_screen.dart';
import 'screens/mood/mood_analytics_screen.dart';
import 'screens/reports/weekly_report_screen.dart';
import 'utils/app_theme.dart';

class AppProviders extends StatelessWidget {
  final Widget child;

  const AppProviders({super.key, required this.child});

  @override
  Widget build(BuildContext context) {
    return MultiProvider(
      providers: [
        Provider(create: (_) => ApiService()),
        Provider(
          create: (context) => ChatService(
            context.read<ApiService>(),
          ),
        ),
        ChangeNotifierProvider(
          create: (context) => ChatProvider(
            context.read<ChatService>(),
          ),
        ),
        ChangeNotifierProvider(
          create: (context) => ReportProvider(
            context.read<ApiService>(),
          ),
        ),
        ChangeNotifierProvider(
          create: (context) => MoodProvider(
            context.read<ApiService>(),
          ),
        ),
      ],
      child: child,
    );
  }
}

void main() async {
  WidgetsFlutterBinding.ensureInitialized();

  // Load environment variables
  await dotenv.load(fileName: "env");

  // Initialize API service
  await ApiService().initialize();

  runApp(const MyApp());
}

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return AppProviders(
      child: MaterialApp(
        title: 'AI Mental Health Care',
        debugShowCheckedModeBanner: false,
        theme: AppTheme.lightTheme,
        darkTheme: AppTheme.darkTheme,
        themeMode: ThemeMode.system, // Follow system theme
        home: const AppInitializer(),
        routes: {
          '/login': (context) => const LoginScreen(),
          '/chat': (context) => const ChatScreen(),
          '/conversations': (context) => const ConversationListScreen(),
          '/mood-analytics': (context) => const MoodAnalyticsScreen(),
          '/weekly-report': (context) => const WeeklyReportScreen(),
        },
      ),
    );
  }
}

class AppInitializer extends StatefulWidget {
  const AppInitializer({super.key});

  @override
  State<AppInitializer> createState() => _AppInitializerState();
}

class _AppInitializerState extends State<AppInitializer> {
  Future<AuthProvider>? _authProviderFuture;

  @override
  void initState() {
    super.initState();
    _initializeApp();
  }

  Future<void> _initializeApp() async {
    final apiService = context.read<ApiService>();
    await apiService.initialize();
    _authProviderFuture = AuthProvider.create(apiService);
    setState(() {});
  }

  @override
  Widget build(BuildContext context) {
    if (_authProviderFuture == null) {
      return const Scaffold(
        body: Center(
          child: CircularProgressIndicator(),
        ),
      );
    }

    return FutureBuilder<AuthProvider>(
      future: _authProviderFuture,
      builder: (context, snapshot) {
        if (snapshot.connectionState == ConnectionState.waiting) {
          return const Scaffold(
            body: Center(
              child: CircularProgressIndicator(),
            ),
          );
        }

        if (snapshot.hasError) {
          return Scaffold(
            body: Center(
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  const Text('Initialization failed'),
                  const SizedBox(height: 16),
                  ElevatedButton(
                    onPressed: () {
                      setState(() {
                        final apiService = context.read<ApiService>();
                        _authProviderFuture = AuthProvider.create(apiService);
                      });
                    },
                    child: const Text('Retry'),
                  ),
                ],
              ),
            ),
          );
        }

        final authProvider = snapshot.data!;
        return ChangeNotifierProvider<AuthProvider>.value(
          value: authProvider,
          child: const AuthWrapper(),
        );
      },
    );
  }
}

class AuthWrapper extends StatelessWidget {
  const AuthWrapper({super.key});

  @override
  Widget build(BuildContext context) {
    return Consumer<AuthProvider>(
      builder: (context, authProvider, child) {
        switch (authProvider.status) {
          case AuthStatus.loading:
            return const Scaffold(
              body: Center(
                child: CircularProgressIndicator(),
              ),
            );
          case AuthStatus.authenticated:
            return const ConversationListScreen();
          case AuthStatus.unauthenticated:
          case AuthStatus.initial:
          default:
            return const LoginScreen();
        }
      },
    );
  }
}
