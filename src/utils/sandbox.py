"""Sandboxed code execution utilities"""

import os
import subprocess
import tempfile
import json
from pathlib import Path
from typing import Dict, Any, Optional, List
import shutil


class CodeSandbox:
    """Execute code in isolated environment"""

    def __init__(
        self,
        timeout: int = 3600,
        max_memory: str = "8GB",
        max_cpu: int = 4,
        use_docker: bool = False
    ):
        self.timeout = timeout
        self.max_memory = max_memory
        self.max_cpu = max_cpu
        self.use_docker = use_docker

    def execute_python(
        self,
        code: str,
        work_dir: Optional[Path] = None,
        env_vars: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """Execute Python code and return results"""

        # Create temporary directory if not provided
        if work_dir is None:
            temp_dir = tempfile.mkdtemp()
            work_dir = Path(temp_dir)
            cleanup = True
        else:
            work_dir = Path(work_dir)
            work_dir.mkdir(exist_ok=True, parents=True)
            cleanup = False

        try:
            # Write code to file
            code_file = work_dir / "experiment.py"
            code_file.write_text(code)

            # Prepare environment
            env = os.environ.copy()
            if env_vars:
                env.update(env_vars)

            # Execute
            if self.use_docker:
                result = self._execute_docker(code_file, work_dir, env)
            else:
                result = self._execute_local(code_file, work_dir, env)

            return result

        finally:
            if cleanup:
                shutil.rmtree(work_dir, ignore_errors=True)

    def _execute_local(
        self,
        code_file: Path,
        work_dir: Path,
        env: Dict[str, str]
    ) -> Dict[str, Any]:
        """Execute locally with subprocess"""

        try:
            result = subprocess.run(
                ["python", str(code_file)],
                cwd=str(work_dir),
                env=env,
                capture_output=True,
                text=True,
                timeout=self.timeout
            )

            return {
                "success": result.returncode == 0,
                "returncode": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "timeout": False
            }

        except subprocess.TimeoutExpired as e:
            return {
                "success": False,
                "returncode": -1,
                "stdout": e.stdout.decode() if e.stdout else "",
                "stderr": e.stderr.decode() if e.stderr else "",
                "timeout": True,
                "error": f"Execution timed out after {self.timeout}s"
            }

        except Exception as e:
            return {
                "success": False,
                "returncode": -1,
                "stdout": "",
                "stderr": str(e),
                "timeout": False,
                "error": str(e)
            }

    def _execute_docker(
        self,
        code_file: Path,
        work_dir: Path,
        env: Dict[str, str]
    ) -> Dict[str, Any]:
        """Execute in Docker container"""

        # Build docker command
        docker_cmd = [
            "docker", "run",
            "--rm",
            "-v", f"{work_dir}:/workspace",
            "-w", "/workspace",
            "--memory", self.max_memory,
            f"--cpus={self.max_cpu}",
            "--network", "none",  # No network access
        ]

        # Add environment variables
        for key, value in env.items():
            docker_cmd.extend(["-e", f"{key}={value}"])

        # Add image and command
        docker_cmd.extend([
            "python:3.10-slim",
            "python", "experiment.py"
        ])

        try:
            result = subprocess.run(
                docker_cmd,
                capture_output=True,
                text=True,
                timeout=self.timeout
            )

            return {
                "success": result.returncode == 0,
                "returncode": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "timeout": False
            }

        except subprocess.TimeoutExpired as e:
            return {
                "success": False,
                "returncode": -1,
                "stdout": e.stdout.decode() if e.stdout else "",
                "stderr": e.stderr.decode() if e.stderr else "",
                "timeout": True,
                "error": f"Execution timed out after {self.timeout}s"
            }

        except Exception as e:
            return {
                "success": False,
                "returncode": -1,
                "stdout": "",
                "stderr": str(e),
                "timeout": False,
                "error": str(e)
            }

    def install_requirements(
        self,
        requirements: List[str],
        work_dir: Path
    ) -> Dict[str, Any]:
        """Install Python packages"""

        # Write requirements file
        req_file = work_dir / "requirements.txt"
        req_file.write_text("\n".join(requirements))

        try:
            result = subprocess.run(
                ["pip", "install", "-r", str(req_file)],
                cwd=str(work_dir),
                capture_output=True,
                text=True,
                timeout=300  # 5 minutes for installation
            )

            return {
                "success": result.returncode == 0,
                "stdout": result.stdout,
                "stderr": result.stderr
            }

        except Exception as e:
            return {
                "success": False,
                "stdout": "",
                "stderr": str(e),
                "error": str(e)
            }
