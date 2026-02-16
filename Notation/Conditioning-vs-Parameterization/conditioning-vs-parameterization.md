# The notation of | for Conditioning and ; for Parameterization in Statistics
Version 0 | Created: 2026-02-16 | Updated: 2026-12-21 03:33 UTC

## Understanding the Notation: Conditioning vs. Parameterization

In machine learning and statistics, symbols like $|$ and $;$ are used to define the relationship between variables, data, and the functions that govern them. Let's break down your example:

$$q_{\phi}(\mathbf{z}|\mathbf{x}) = \mathcal{N}(\mathbf{z}; \boldsymbol{\mu}, \boldsymbol{\Sigma})$$

------------------------------------------------------------------------

### 1. The Pipe ($|$): Conditioning on Random Variables

The vertical bar $|$ denotes **conditional probability**. It tells us that the value of one random variable depends on the observed value of another.

- **Meaning:** $q(\mathbf{z} | \mathbf{x})$ is "the probability (or density) of $\mathbf{z}$ **given** that we have observed $\mathbf{x}$."
- **Role in AI:** This is common in **Encoders** (like in VAEs). We have an input $\mathbf{x}$ (e.g., an image), and we want to find the distribution of its latent representation $\mathbf{z}$.
- **Key Distinction:** Both $\mathbf{z}$ and $\mathbf{x}$ are treated as **random variables** within the probabilistic model.

------------------------------------------------------------------------

### 2. The Semicolon ($;$): Parameterization

The semicolon $;$ separates the **random variables** from the **parameters** that define the shape of the distribution.

- **Meaning:** $\mathcal{N}(\mathbf{z}; \boldsymbol{\mu}, \boldsymbol{\Sigma})$ means "the value of the Normal distribution at point $\mathbf{z}$, where the distribution is defined by mean $\boldsymbol{\mu}$ and covariance $\boldsymbol{\Sigma}$."
- **The Subscript Exception:** In the term $q_{\phi}(\mathbf{z}|\mathbf{x})$, the $\phi$ is also a parameter. Sometimes authors use $q(\mathbf{z} | \mathbf{x}; \phi)$ interchangeably with the subscript notation.
- **Role in AI:** Parameters (like $\phi$, $\boldsymbol{\mu}$, or weights $\mathbf{W}$) are usually the values we update during **training** via gradient descent. They are not random variables we "observe" from data, but "knobs" we turn to fit the data.

------------------------------------------------------------------------

### Summary Table

| Symbol | Name | Usage | Context in $q_{\phi}(\mathbf{z} \mid \mathbf{x})$ |
|--------|------|-------|------|
| **$\mid$** | Pipe | **Conditioning** | Links two random variables ($\mathbf{z}$ depends on $\mathbf{x}$). |
| **$;$** | Semicolon | **Parameterization** | Links a variable to its fixed constants ($\boldsymbol{\mu}, \boldsymbol{\Sigma}$). |
| **$_{\phi}$** | Subscript | **Parameterization** | Indicates the function $q$ is learned/governed by weights $\phi$. |

------------------------------------------------------------------------

### Visualization of the Normal Distribution Parameters

In your equation, the parameters following the semicolon define the "geometry" of the latent space:

$$\boldsymbol{\mu} = \begin{pmatrix} \mu_1 \cr \mu_2 \end{pmatrix}, \boldsymbol{\Sigma} = \begin{pmatrix} \sigma_{11} & \sigma_{12} \cr \sigma_{21} & \sigma_{22} \end{pmatrix}$$

Would you like me to explain how the Reparameterization Trick uses these parameters to allow backpropagation through the sampling process?
