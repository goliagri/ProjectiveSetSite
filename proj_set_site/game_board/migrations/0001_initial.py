from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name='Game',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('num_points_on_cards', models.PositiveSmallIntegerField(default=6)),
                ('num_cards_in_play', models.PositiveSmallIntegerField(default=7)),
                ('score', models.IntegerField(default=0)),
                ('is_active', models.BooleanField(default=True)),
            ],
        ),
        migrations.CreateModel(
            name='Card',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('points', models.CharField(max_length=30)),
                ('loc', models.CharField(max_length=30)),
                ('selected', models.BooleanField(default=False)),
                ('game', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='cards', to='game_board.game')),
            ],
        ),
        migrations.CreateModel(
            name='PlayPosition',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('pos_id', models.IntegerField()),
                ('card', models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, to='game_board.card')),
                ('game', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='play_positions', to='game_board.game')),
            ],
        ),
        migrations.AddConstraint(
            model_name='playposition',
            constraint=models.UniqueConstraint(fields=('game', 'pos_id'), name='unique_position_per_game'),
        ),
    ]
