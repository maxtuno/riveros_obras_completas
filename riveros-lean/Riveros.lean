import Riveros.AddCube
import Riveros.Affine
import Riveros.AffineGen
import Riveros.Builder
import Riveros.Circuit
import Riveros.ClauseMask
import Riveros.Clonic
import Riveros.CompileMachine
import Riveros.Complexity
import Riveros.ComplexityClosure
import Riveros.Config
import Riveros.Contain
import Riveros.CubeDiff
import Riveros.CubeInter
import Riveros.Cubes
import Riveros.CubeVolume
import Riveros.Dfcnf
import Riveros.Dispatch
import Riveros.Dsop
import Riveros.Encoding
import Riveros.FourierSparsity
import Riveros.Hess
import Riveros.Machine
import Riveros.MaskAlgebra
import Riveros.Mux
import Riveros.Parity
import Riveros.Query
import Riveros.SATEquation
import Riveros.SatVerifier
import Riveros.Tableau
import Riveros.Trans
import Riveros.Walsh
import Riveros.Witness

/-!
# Riveros — formalización en Lean 4 de las Obras de Oscar Riveros

Raíz de la biblioteca: importa los 32 módulos del proyecto. Con

```lean
import Riveros
```

se tiene todo el desarrollo.

Recorrido por dependencias:

* **La ecuación SAT generalizada**: `Riveros.SATEquation`, `Riveros.ClauseMask`,
  `Riveros.Parity`, `Riveros.MaskAlgebra`, `Riveros.CubeVolume`, `Riveros.Cubes`.
* **Subcubos y DSOP**: `Riveros.CubeDiff`, `Riveros.AddCube`, `Riveros.Witness`,
  `Riveros.Dsop`, `Riveros.CubeInter`, `Riveros.Contain`, `Riveros.Query`,
  `Riveros.Dfcnf`.
* **Fourier**: `Riveros.Walsh`, `Riveros.Hess`, `Riveros.FourierSparsity`,
  `Riveros.Affine`, `Riveros.AffineGen`.
* **Complejidad**: `Riveros.Complexity`, `Riveros.Encoding`, `Riveros.SatVerifier`,
  `Riveros.ComplexityClosure`.
* **Cook–Levin (en curso)**: `Riveros.Machine`, `Riveros.CompileMachine`,
  `Riveros.Config`, `Riveros.Tableau`, `Riveros.Circuit`, `Riveros.Builder`,
  `Riveros.Trans`, `Riveros.Mux`, `Riveros.Dispatch`.

Todo se apoya sólo en el núcleo de Lean 4 (`Init`). Estado y fuentes en
`../docs/PLAN_PRUEBAS_LEAN.md`.
-/
