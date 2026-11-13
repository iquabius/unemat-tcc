// O formulário da seção "Evite estados redundantes" da documentação do
// React, "Escolhendo a Estrutura do Estado"
// (https://pt-br.react.dev/learn/choosing-the-state-structure#avoid-redundant-state),
// copiado como está; cópia em acervo/meta2026h-estrutura-estado.md,
// l. 290-328.

// #region listagem
import { useState } from 'react';

export default function Form() {
  const [firstName, setFirstName] = useState('');
  const [lastName, setLastName] = useState('');

  const fullName = firstName + ' ' + lastName;

  function handleFirstNameChange(e) {
    setFirstName(e.target.value);
  }

  function handleLastNameChange(e) {
    setLastName(e.target.value);
  }

  return (
    <>
      <h2>Vamos fazer seu check-in</h2>
      <label>
        Primeiro nome:{' '}
        <input
          value={firstName}
          onChange={handleFirstNameChange}
        />
      </label>
      <label>
        Sobrenome:{' '}
        <input
          value={lastName}
          onChange={handleLastNameChange}
        />
      </label>
      <p>
        Seu ticket será emitido para: <b>{fullName}</b>
      </p>
    </>
  );
}
// #endregion listagem
