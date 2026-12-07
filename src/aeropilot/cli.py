"""CLI for AeroPilot - Train, Evaluate, Dashboard."""

import sys
from pathlib import Path
from datetime import datetime
import json
import subprocess

import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from .config import load_planet, load_vehicle, load_landing_criteria, load_training_config
from .agent.train import train_ppo
from .eval.runner import EvaluationRunner, save_evaluation

app = typer.Typer(
    name="aeropilot",
    help="AeroPilot - Autonomous Rocket Landing Simulator",
    add_completion=False,
)
console = Console()


@app.command()
def train(
    config: Path = typer.Option("configs/train_ppo.yaml", "--config", "-c", help="Training config YAML"),
    output: Path = typer.Option(None, "--output", "-o", help="Output directory"),
    n_envs: int = typer.Option(8, "--n-envs", help="Number of parallel environments"),
    device: str = typer.Option("auto", "--device", help="Device: auto, cpu, cuda"),
):
    """Train PPO agent for rocket landing."""
    console.print(Panel.fit("ROCKET [bold]AeroPilot Training[/bold]", border_style="blue"))

    # Load config
    config_name = config.stem
    training_config = load_training_config(config_name)
    console.print(f"Loaded config: [cyan]{config_name}[/cyan]")
    console.print(f"Planet: [green]{training_config.env_planet}[/green]")
    console.print(f"Vehicle: [green]{training_config.env_vehicle}[/green]")
    console.print(f"Total timesteps: [yellow]{training_config.ppo.total_timesteps:,}[/yellow]")

    # Determine output directory
    if output is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        # Simple hash from config
        import hashlib
        config_str = f"{training_config.env_planet}_{training_config.env_vehicle}_{training_config.ppo.total_timesteps}"
        config_hash = hashlib.sha256(config_str.encode()).hexdigest()[:8]
        output = Path(f"experiments/{timestamp}_{config_hash}")

    console.print(f"Output directory: [cyan]{output}[/cyan]")

    # Train
    model_path = train_ppo(
        config=training_config,
        output_dir=output,
        n_envs=n_envs,
        device=device,
    )

    console.print(Panel.fit(
        f"[bold green]Training Complete![/bold green]\n"
        f"Model saved to: [cyan]{model_path}[/cyan]",
        border_style="green"
    ))


@app.command()
def eval(
    model: Path = typer.Argument(..., help="Path to model.zip"),
    planet: str = typer.Option("earth", "--planet", "-p", help="Planet name (earth)"),
    vehicle: str = typer.Option("rocket_vtv", "--vehicle", "-v", help="Vehicle name"),
    landing_criteria: str = typer.Option("landing_criteria", "--landing-criteria", help="Landing criteria config"),
    episodes: int = typer.Option(100, "--episodes", "-e", help="Number of episodes"),
    output: Path = typer.Option(None, "--output", "-o", help="Output directory"),
    deterministic: bool = typer.Option(True, "--deterministic/--stochastic", help="Use deterministic policy"),
):
    """Evaluate trained model with statistical rigor."""
    console.print(Panel.fit("📊 [bold]AeroPilot Evaluation[/bold]", border_style="green"))

    if not model.exists():
        console.print(f"[red]Model not found: {model}[/red]")
        raise typer.Exit(1)

    if output is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output = Path(f"experiments/eval_{timestamp}")

    console.print(f"Model: [cyan]{model}[/cyan]")
    console.print(f"Planet: [green]{planet}[/green]")
    console.print(f"Vehicle: [green]{vehicle}[/green]")
    console.print(f"Episodes: [yellow]{episodes}[/yellow]")
    console.print(f"Output: [cyan]{output}[/cyan]")

    runner = EvaluationRunner(
        model_path=model,
        planet=planet,
        vehicle=vehicle,
        landing_criteria=landing_criteria,
        n_episodes=episodes,
        deterministic=deterministic,
    )

    result = runner.run()
    save_evaluation(result, output)

    # Print summary
    agg = result.aggregates
    table = Table(title="Evaluation Summary", show_header=True, header_style="bold magenta")
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green")

    table.add_row("Episodes", str(agg.n_episodes))
    table.add_row("Success Rate", f"{agg.success_rate:.1%}")
    table.add_row("Success Rate 95% CI", f"{agg.success_rate_ci_low:.1%} - {agg.success_rate_ci_high:.1%}")
    table.add_row("Crash Rate", f"{agg.crash_rate:.1%}")
    table.add_row("Hard Landing Rate", f"{agg.hard_landing_rate:.1%}")
    table.add_row("Tip Over Rate", f"{agg.tip_over_rate:.1%}")
    table.add_row("Abort Fuel Rate", f"{agg.abort_fuel_rate:.1%}")
    table.add_row("Mean Reward", f"{agg.mean_reward:.2f}")
    table.add_row("Reward 95% CI", f"{agg.reward_ci_low:.2f} - {agg.reward_ci_high:.2f}")

    if agg.success_rate > 0:
        table.add_row("Final Vel Z (success)", f"{agg.mean_final_vel_z:.2f} ± {agg.std_final_vel_z:.2f} m/s")
        table.add_row("Final Vel X (success)", f"{agg.mean_final_vel_x:.2f} ± {agg.std_final_vel_x:.2f} m/s")
        table.add_row("Final Angle (success)", f"{agg.mean_final_angle_deg:.2f} ± {agg.std_final_angle_deg:.2f} deg")

    console.print(table)
    console.print(f"\nResults saved to: [cyan]{output}[/cyan]")


@app.command()
def dashboard(
    port: int = typer.Option(8501, "--port", help="Streamlit port"),
    host: str = typer.Option("localhost", "--host", help="Streamlit host"),
):
    """Launch Streamlit dashboard."""
    console.print(Panel.fit("🖥️ [bold]AeroPilot Dashboard[/bold]", border_style="magenta"))
    console.print(f"Starting dashboard at [cyan]http://{host}:{port}[/cyan]")
    console.print("Press Ctrl+C to stop")

    import subprocess
    try:
        subprocess.run([
            "streamlit", "run", "src/aeropilot/dashboard/app.py",
            "--server.port", str(port),
            "--server.address", host,
            "--browser.gatherUsageStats", "false",
        ], check=True)
    except KeyboardInterrupt:
        console.print("\n[yellow]Dashboard stopped[/yellow]")
    except FileNotFoundError:
        console.print("[red]Streamlit not found. Install with: pip install streamlit[/red]")
        raise typer.Exit(1)


@app.command()
def info(
    planet: str = typer.Option(None, "--planet", "-p", help="Planet name (earth)"),
    vehicle: str = typer.Option(None, "--vehicle", "-v", help="Vehicle name"),
):
    """Print configuration information."""
    console.print(Panel.fit("INFO [bold]AeroPilot Config Info[/bold]", border_style="cyan"))

    if planet:
        p = load_planet(planet)
        table = Table(title=f"Planet: {p.name}", show_header=True)
        table.add_column("Parameter", style="cyan")
        table.add_column("Value", style="green")
        for k, v in p.model_dump().items():
            table.add_row(k, str(v))
        console.print(table)

    if vehicle:
        v = load_vehicle(vehicle)
        table = Table(title=f"Vehicle: {v.vehicle_type.value}", show_header=True)
        table.add_column("Parameter", style="cyan")
        table.add_column("Value", style="green")
        for k, val in v.model_dump().items():
            if k not in ["engines", "legs", "rcs", "inertia_tensor_kgm2", "cg_location_m", "engine_positions_m"]:
                table.add_row(k, str(val))
        console.print(table)

        # Engines
        if v.engines:
            eng_table = Table(title="Engines", show_header=True)
            eng_table.add_column("Param", style="cyan")
            eng_table.add_column("Value", style="green")
            for i, e in enumerate(v.engines):
                for k, val in e.model_dump().items():
                    eng_table.add_row(f"Engine {i}: {k}", str(val))
            console.print(eng_table)

    # If neither specified, show all available
    if not planet and not vehicle:
        console.print("[bold]Available Planets:[/bold]")
        for p_name in ["earth", "moon", "mars"]:
            p = load_planet(p_name)
            console.print(f"  • {p.name}: g={p.gravity} m/s², atmosphere={'yes' if p.has_atmosphere else 'no'}")

        console.print("\n[bold]Available Vehicles:[/bold]")
        for v_name in ["rocket_vtv", "lander"]:
            v = load_vehicle(v_name)
            console.print(f"  • {v.vehicle_type.value}: mass={v.dry_mass_kg} kg, thrust={v.total_max_thrust_N/1000:.0f} kN")


@app.command()
def version():
    """Show version information."""
    try:
        git_commit = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], text=True).strip()
    except Exception:
        git_commit = "unknown"

    console.print(Panel.fit(
        f"AeroPilot v0.1.0\n"
        f"Git: {git_commit}\n"
        f"Python: {sys.version.split()[0]}",
        title="Version Info",
        border_style="blue"
    ))


if __name__ == "__main__":
    app()