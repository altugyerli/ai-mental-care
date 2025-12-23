import 'package:flutter/material.dart';
import '../utils/app_theme.dart';

/// Gradient background widget for screens
class GradientBackground extends StatelessWidget {
  final Widget child;
  final bool useDarkGradient;
  final List<Color>? customColors;

  const GradientBackground({
    super.key,
    required this.child,
    this.useDarkGradient = false,
    this.customColors,
  });

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark || useDarkGradient;
    
    return Container(
      decoration: BoxDecoration(
        gradient: customColors != null
            ? LinearGradient(
                begin: Alignment.topCenter,
                end: Alignment.bottomCenter,
                colors: customColors!,
              )
            : isDark
                ? AppTheme.backgroundGradientDark
                : AppTheme.backgroundGradientLight,
      ),
      child: child,
    );
  }
}

/// Animated gradient background with subtle movement
class AnimatedGradientBackground extends StatefulWidget {
  final Widget child;

  const AnimatedGradientBackground({
    super.key,
    required this.child,
  });

  @override
  State<AnimatedGradientBackground> createState() => _AnimatedGradientBackgroundState();
}

class _AnimatedGradientBackgroundState extends State<AnimatedGradientBackground>
    with SingleTickerProviderStateMixin {
  late AnimationController _controller;
  late Animation<Alignment> _topAlignment;
  late Animation<Alignment> _bottomAlignment;

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(
      duration: const Duration(seconds: 10),
      vsync: this,
    )..repeat(reverse: true);

    _topAlignment = TweenSequence<Alignment>([
      TweenSequenceItem(
        tween: Tween<Alignment>(
          begin: Alignment.topLeft,
          end: Alignment.topRight,
        ),
        weight: 1,
      ),
      TweenSequenceItem(
        tween: Tween<Alignment>(
          begin: Alignment.topRight,
          end: Alignment.centerRight,
        ),
        weight: 1,
      ),
    ]).animate(_controller);

    _bottomAlignment = TweenSequence<Alignment>([
      TweenSequenceItem(
        tween: Tween<Alignment>(
          begin: Alignment.bottomRight,
          end: Alignment.bottomLeft,
        ),
        weight: 1,
      ),
      TweenSequenceItem(
        tween: Tween<Alignment>(
          begin: Alignment.bottomLeft,
          end: Alignment.centerLeft,
        ),
        weight: 1,
      ),
    ]).animate(_controller);
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    
    return AnimatedBuilder(
      animation: _controller,
      builder: (context, child) {
        return Container(
          decoration: BoxDecoration(
            gradient: LinearGradient(
              begin: _topAlignment.value,
              end: _bottomAlignment.value,
              colors: isDark
                  ? [
                      const Color(0xFF1E1B4B),
                      const Color(0xFF312E81),
                      const Color(0xFF0F172A),
                    ]
                  : [
                      const Color(0xFFE0E7FF),
                      const Color(0xFFC7D2FE),
                      const Color(0xFFF5F3FF),
                    ],
            ),
          ),
          child: widget.child,
        );
      },
    );
  }
}
