import VOTKP.VisibleWall

-- False extension of the real-axis rule to complex indices.
example : VOTKP.VisibleWall.intensity 3 3 ≤ 1 / 2 := by
  norm_num [VOTKP.VisibleWall.intensity]
