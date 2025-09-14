<template>
  <div class="market-news card">
    <h3>Market News & Sentiment</h3>
    <ul>
      <li>
        <p>SEBI introduces new liquidity window for corporate bonds.</p> 
        <span class="sentiment positive">Positive</span>
      </li>
      <li>
        <p>RBI holds repo rate steady, bond yields react.</p> 
        <span class="sentiment neutral">Neutral</span>
      </li>
      <li>
        <p>Issuer XYZ Corp faces credit rating downgrade.</p> 
        <span class="sentiment negative">Negative</span>
      </li>
    </ul>
  </div>
</template>

<style scoped>
h3 {
  color: var(--color-primary);
  margin-top: 0;
  border-bottom: 1px solid var(--color-border);
  padding-bottom: 0.5rem;
}
ul {
  list-style: none;
  padding: 0;
}
li {
  padding: var(--spacing-unit) 0;
  border-bottom: 1px solid var(--color-border);
}
li:last-child {
  border-bottom: none;
  padding-bottom: 0;
}
li p {
  margin-bottom: 0.25rem;
}
.sentiment {
  display: inline-block;
  font-size: 0.8rem;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 12px;
  color: white;
  text-transform: uppercase;
}
.positive { background-color: var(--color-success); }
.neutral { background-color: var(--color-text-secondary); }
.negative { background-color: var(--color-danger); }
</style>