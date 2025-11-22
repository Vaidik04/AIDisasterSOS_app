import 'package:flutter/material.dart';
import 'package:disaster_sos/src/ui/sos/sos_screen.dart';

class DisasterSosApp extends StatelessWidget {
  const DisasterSosApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Disaster SOS',
      theme: ThemeData(
        useMaterial3: true,
        colorScheme: ColorScheme.fromSeed(seedColor: Colors.red),
      ),
      home: const SosScreen(),
    );
  }
}

