import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:disaster_sos/src/app.dart';
import 'package:disaster_sos/src/services/sos_service.dart';
import 'package:disaster_sos/src/services/mesh_service.dart';
import 'package:disaster_sos/src/services/location_service.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  
  final sosService = SosService(baseUrl: 'http://10.0.2.2:5000');
  final meshService = MeshService();
  final locationService = LocationService();
  
  await locationService.initialize();
  
  runApp(MultiProvider(
    providers: [
      Provider<SosService>.value(value: sosService),
      Provider<MeshService>.value(value: meshService),
      Provider<LocationService>.value(value: locationService),
    ],
    child: const DisasterSosApp(),
  ));
}

