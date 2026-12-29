"""Generate a mobile-friendlier suburban world for the browser walking demo."""
import json
import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

import bpy
import procgen_maps


def require_finished(label, result):
    if result != {"FINISHED"}:
        raise RuntimeError(f"{label} did not finish: {result}")
    print(f"[PASS] {label}")


def main():
    output_dir = Path(os.environ.get("PROCGEN_OUTPUT_DIR", "output")).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    procgen_maps.register()
    try:
        settings = bpy.context.scene.procgen_maps
        settings.preset = "VORSTADT"
        settings.seed = int(os.environ.get("PROCGEN_SEED", "42"))
        settings.graphics_level = "PERFORMANCE"
        settings.night_mode = False
        settings.lighting_preset = "AFTERNOON"
        settings.export_directory = str(output_dir) + os.sep
        settings.export_naming = "GODOT"
        settings.export_collision = True
        settings.export_lods = True
        settings.export_walkable = True
        settings.export_animations = False
        settings.showcase_angle = "overview"
        settings.showcase_width = 960
        settings.showcase_height = 540
        settings.showcase_samples = 8

        require_finished("Generate terrain", bpy.ops.procgen_maps.generate_terrain())
        require_finished("Generate suburban city", bpy.ops.procgen_maps.generate_city())
        require_finished("Validate generated map", bpy.ops.procgen_maps.validate_map())
        require_finished("Export game-ready GLB", bpy.ops.procgen_maps.export_gltf())
        require_finished("Export map statistics", bpy.ops.procgen_maps.export_json())
        require_finished("Export 2D street map", bpy.ops.procgen_maps.export_svg())
        require_finished("Render preview image", bpy.ops.procgen_maps.render_showcase())

        expected = ["procgen_maps.glb", "procgen_maps.json", "procgen_maps.svg", "procgen_maps_showcase.png"]
        files = []
        for name in expected:
            path = output_dir / name
            if not path.is_file() or path.stat().st_size == 0:
                raise RuntimeError(f"Expected output missing or empty: {path}")
            files.append({"name": name, "bytes": path.stat().st_size})
        report = {
            "generator": "Procgen Maps", "preset": settings.preset, "seed": settings.seed,
            "validation": settings.validation_summary, "objects": settings.stat_objects,
            "vertices": settings.stat_vertices, "faces": settings.stat_faces,
            "generation_seconds": settings.stat_generate_seconds, "outputs": files,
        }
        (output_dir / "generation-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
        print("[PASS] All expected output files exist and are non-empty")
        print(json.dumps(report, indent=2))
    finally:
        procgen_maps.unregister()


if __name__ == "__main__":
    main()
