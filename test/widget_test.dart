
import 'package:flutter_test/flutter_test.dart';
import 'package:accesos_vasculares/main.dart';

void main() {
  testWidgets(
    'La aplicación inicia correctamente',
    (WidgetTester tester) async {
      await tester.pumpWidget(
        const AccesosVascularesApp(),
      );

      expect(
        find.byType(AccesosVascularesApp),
        findsOneWidget,
      );
    },
  );
}
