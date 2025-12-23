import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../../providers/mood_provider.dart';
import '../../widgets/gradient_background.dart';
import '../../widgets/glass_card.dart';
import '../../widgets/mood_indicator.dart';
import '../../utils/app_theme.dart';

/// Mood Analytics Screen - shows user's emotional trends and history
class MoodAnalyticsScreen extends StatefulWidget {
  const MoodAnalyticsScreen({super.key});

  @override
  State<MoodAnalyticsScreen> createState() => _MoodAnalyticsScreenState();
}

class _MoodAnalyticsScreenState extends State<MoodAnalyticsScreen>
    with SingleTickerProviderStateMixin {
  late TabController _tabController;
  String _selectedPeriod = '30';

  @override
  void initState() {
    super.initState();
    _tabController = TabController(length: 3, vsync: this);
    WidgetsBinding.instance.addPostFrameCallback((_) {
      _loadData();
    });
  }

  @override
  void dispose() {
    _tabController.dispose();
    super.dispose();
  }

  Future<void> _loadData() async {
    final days = int.parse(_selectedPeriod);
    await context.read<MoodProvider>().loadAll(days: days);
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      extendBodyBehindAppBar: true,
      appBar: _buildAppBar(),
      body: GradientBackground(
        child: SafeArea(
          child: Consumer<MoodProvider>(
            builder: (context, moodProvider, child) {
              if (moodProvider.status == MoodStatus.loading) {
                return _buildLoadingState();
              }
              
              if (moodProvider.status == MoodStatus.error) {
                return _buildErrorState(moodProvider.errorMessage ?? 'Bir hata oluştu');
              }
              
              return _buildContent(moodProvider);
            },
          ),
        ),
      ),
    );
  }

  PreferredSizeWidget _buildAppBar() {
    return AppBar(
      backgroundColor: Colors.transparent,
      elevation: 0,
      title: const Text('Ruh Durumu Analizi'),
      actions: [
        PopupMenuButton<String>(
          icon: const Icon(Icons.calendar_today_rounded),
          initialValue: _selectedPeriod,
          onSelected: (value) {
            setState(() => _selectedPeriod = value);
            _loadData();
          },
          itemBuilder: (context) => [
            const PopupMenuItem(value: '7', child: Text('Son 7 gün')),
            const PopupMenuItem(value: '30', child: Text('Son 30 gün')),
            const PopupMenuItem(value: '90', child: Text('Son 90 gün')),
          ],
        ),
      ],
      bottom: TabBar(
        controller: _tabController,
        tabs: const [
          Tab(text: 'Özet'),
          Tab(text: 'Grafik'),
          Tab(text: 'Geçmiş'),
        ],
        indicatorColor: AppTheme.primaryColor,
        labelColor: AppTheme.primaryColor,
      ),
    );
  }

  Widget _buildLoadingState() {
    return const Center(
      child: CircularProgressIndicator(),
    );
  }

  Widget _buildErrorState(String message) {
    return Center(
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Icon(Icons.error_outline, size: 48, color: AppTheme.moodNegative),
          const SizedBox(height: 16),
          Text(message, style: const TextStyle(color: Colors.white)),
          const SizedBox(height: 16),
          ElevatedButton(
            onPressed: _loadData,
            child: const Text('Tekrar Dene'),
          ),
        ],
      ),
    );
  }

  Widget _buildContent(MoodProvider provider) {
    return TabBarView(
      controller: _tabController,
      children: [
        _buildSummaryTab(provider.analytics),
        _buildChartTab(provider.analytics),
        _buildHistoryTab(provider.history),
      ],
    );
  }

  Widget _buildSummaryTab(Map<String, dynamic>? analytics) {
    if (analytics == null) {
      return const Center(child: Text('Henüz veri yok', style: TextStyle(color: Colors.white)));
    }
    return SingleChildScrollView(
      padding: const EdgeInsets.all(AppTheme.spacingM),
      child: Column(
        children: [
          // Current trend card
          GlassCard(
            child: Column(
              children: [
                Row(
                  children: [
                    Container(
                      width: 60,
                      height: 60,
                      decoration: BoxDecoration(
                        color: AppTheme.moodPositive.withOpacity(0.2),
                        shape: BoxShape.circle,
                      ),
                      child: Icon(
                        Icons.trending_up_rounded,
                        color: AppTheme.moodPositive,
                        size: 30,
                      ),
                    ),
                    const SizedBox(width: 16),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            'Genel Trendiniz',
                            style: TextStyle(
                              color: Colors.grey[600],
                              fontSize: 14,
                            ),
                          ),
                          const SizedBox(height: 4),
                          Text(
                            'İyileşiyor 📈',
                            style: TextStyle(
                              fontSize: 24,
                              fontWeight: FontWeight.bold,
                              color: AppTheme.moodPositive,
                            ),
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 16),
                Text(
                  'Son $_selectedPeriod günde ${analytics?['total_entries'] ?? 0} ruh durumu kaydı yapıldı.',
                  style: TextStyle(color: Colors.grey[700]),
                ),
              ],
            ),
          ),
          
          const SizedBox(height: 16),
          
          // Mood distribution
          GlassCard(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text(
                  'Duygu Dağılımı',
                  style: TextStyle(
                    fontSize: 18,
                    fontWeight: FontWeight.bold,
                  ),
                ),
                const SizedBox(height: 16),
                _buildMoodDistributionBars(analytics),
              ],
            ),
          ),
          
          const SizedBox(height: 16),
          
          // Common emotions
          GlassCard(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text(
                  'En Sık Duygular',
                  style: TextStyle(
                    fontSize: 18,
                    fontWeight: FontWeight.bold,
                  ),
                ),
                const SizedBox(height: 16),
                _buildEmotionChips(analytics),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildMoodDistributionBars(Map<String, dynamic>? analytics) {
    final distribution = analytics?['mood_distribution'] as Map<String, dynamic>? ?? {};
    final total = distribution.values.fold<int>(0, (sum, v) => sum + (v as int));
    
    return Column(
      children: distribution.entries.map((entry) {
        final percentage = total > 0 ? (entry.value as int) / total : 0.0;
        final color = AppTheme.getMoodColor(entry.key);
        
        return Padding(
          padding: const EdgeInsets.symmetric(vertical: 8),
          child: Row(
            children: [
              SizedBox(
                width: 80,
                child: Text(
                  entry.key.substring(0, 1).toUpperCase() + entry.key.substring(1),
                  style: TextStyle(
                    color: Colors.grey[700],
                    fontWeight: FontWeight.w500,
                  ),
                ),
              ),
              Expanded(
                child: Stack(
                  children: [
                    Container(
                      height: 24,
                      decoration: BoxDecoration(
                        color: Colors.grey[200],
                        borderRadius: BorderRadius.circular(12),
                      ),
                    ),
                    FractionallySizedBox(
                      widthFactor: percentage,
                      child: Container(
                        height: 24,
                        decoration: BoxDecoration(
                          color: color,
                          borderRadius: BorderRadius.circular(12),
                        ),
                      ),
                    ),
                  ],
                ),
              ),
              const SizedBox(width: 12),
              Text(
                '${entry.value}',
                style: TextStyle(
                  fontWeight: FontWeight.bold,
                  color: color,
                ),
              ),
            ],
          ),
        );
      }).toList(),
    );
  }

  Widget _buildEmotionChips(Map<String, dynamic>? analytics) {
    final emotions = analytics?['common_emotions'] as List<dynamic>? ?? [];
    
    return Wrap(
      spacing: 8,
      runSpacing: 8,
      children: emotions.map((e) {
        return Chip(
          label: Text('${e['emotion']} (${e['count']})'),
          backgroundColor: AppTheme.primaryColor.withOpacity(0.1),
          labelStyle: TextStyle(color: AppTheme.primaryColor),
        );
      }).toList(),
    );
  }

  Widget _buildChartTab(Map<String, dynamic>? analytics) {
    final weeklySummary = analytics?['weekly_summary'] as List<dynamic>? ?? [];
    
    return SingleChildScrollView(
      padding: const EdgeInsets.all(AppTheme.spacingM),
      child: Column(
        children: [
          GlassCard(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text(
                  'Haftalık Özet',
                  style: TextStyle(
                    fontSize: 18,
                    fontWeight: FontWeight.bold,
                  ),
                ),
                const SizedBox(height: 24),
                ...weeklySummary.map((week) => _buildWeekBar(week)).toList(),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildWeekBar(Map<String, dynamic> week) {
    final color = AppTheme.getMoodColor(week['dominant_mood']);
    final count = week['entry_count'] as int;
    
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 8),
      child: Row(
        children: [
          SizedBox(
            width: 100,
            child: Text(
              week['week_start'].toString().substring(5),
              style: TextStyle(color: Colors.grey[600]),
            ),
          ),
          Expanded(
            child: Container(
              height: 40,
              decoration: BoxDecoration(
                gradient: LinearGradient(
                  colors: [color.withOpacity(0.8), color.withOpacity(0.4)],
                ),
                borderRadius: BorderRadius.circular(8),
              ),
              child: Center(
                child: Text(
                  '$count kayıt - ${week['dominant_mood']}',
                  style: const TextStyle(
                    color: Colors.white,
                    fontWeight: FontWeight.w500,
                  ),
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildHistoryTab(List<Map<String, dynamic>> history) {
    return ListView.builder(
      padding: const EdgeInsets.all(AppTheme.spacingM),
      itemCount: history.length,
      itemBuilder: (context, index) {
        final record = history[index];
        return _buildHistoryItem(record);
      },
    );
  }

  Widget _buildHistoryItem(Map<String, dynamic> record) {
    final timestamp = DateTime.parse(record['created_at'] as String);
    
    return Padding(
      padding: const EdgeInsets.only(bottom: 12),
      child: GlassCard(
        child: Row(
          children: [
            MoodIndicator(
              mood: record['overall_mood'] as String?,
              size: 40,
              showLabel: false,
            ),
            const SizedBox(width: 16),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    record['emotional_summary'] as String? ?? '',
                    style: const TextStyle(fontSize: 14),
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                  ),
                  const SizedBox(height: 4),
                  Text(
                    '${timestamp.day}/${timestamp.month}/${timestamp.year}',
                    style: TextStyle(
                      color: Colors.grey[500],
                      fontSize: 12,
                    ),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}
