# Auto-Repetidor de Tecla

Ferramenta simples em Python para repetir automaticamente uma tecla do teclado — útil para jogos que exigem apertar a mesma tecla várias vezes (auto-attack, farm, etc).

## Funcionalidades

- Janela pequena e simples, sem terminal visível.
- Escolha qual tecla repetir.
- Ajuste o intervalo de repetição (50ms a 1000ms) com um slider.
- Liga/desliga pelo botão **ou** pelo atalho global **Scroll Lock**, funcionando mesmo com o jogo em foco.
- Minimiza para a bandeja do sistema (ícone próximo ao relógio).

## Aviso importante

Antes de usar isso em qualquer jogo online, **verifique os termos de uso** do jogo. Muitos jogos proíbem automação de teclado mesmo sem anti-cheat agressivo, e o uso é de responsabilidade de quem executa a ferramenta.

## Instalação

Requer Python 3.9 ou superior.

```bash
git clone https://github.com/SEU_USUARIO/auto-repetidor.git
cd auto-repetidor
pip install -r requirements.txt
```

## Uso

```bash
python auto_repetidor.pyw
```

> No Windows, dar duplo clique no arquivo `auto_repetidor.pyw` também funciona e não abre janela de terminal.

### Permissões no Windows

A biblioteca `keyboard` precisa de privilégios elevados para capturar o atalho global (Scroll Lock) em alguns sistemas. Se o atalho não funcionar, execute como **Administrador**.

## Estrutura do projeto

```
auto-repetidor/
├── auto_repetidor.pyw   # Script principal (interface + lógica)
├── requirements.txt     # Dependências
└── README.md
```

## Licença

Uso livre para fins pessoais.
