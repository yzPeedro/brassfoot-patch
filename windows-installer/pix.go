package main

// Payload EMV Pix voluntário fornecido pelo mantenedor. Não contém valor fixo,
// não cria cobrança e não requer conexão de rede nem dados do usuário.
const pixPayload = "00020126950014BR.GOV.BCB.PIX0136dd20e247-c861-44a1-9a21-2ddb827465e90233Ajuda simbolica do Patch Brasfoot5204000053039865802BR5925Pedro Henrique Pessoa Cru6009SAO PAULO62140510pwfDIayXeh63041A07"

// QR com correção M e quiet zone de 4 módulos. Gerado localmente do
// pixPayload (61x61 bits, row-major, MSB-first). Não chamar APIs externas.
const pixQRSize = 65
const pixQRBitsBase64 = "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA/t4a08xvP4BBYbLheTSQQC6fUATORMugF1j4ij1OJdALp9pj5DiS6AQRhm8WdxEEA/qqqqqqqv4AAVVVxw8EAAC3abS+csalgFTrxk+guunAKaHIKJNf1KAOmP/hFCUYoAY5WNjFUwEIAkH0KWbW4+gCD6pkXOvAzAABnMkFoFsVALfNLPOFfqKAUl0GJhyvJkABlPtEirn4gBUFKx+hcp+wCeL2VtIJfPAG7K4M2kuG3AF5eadD1c4SALLmCAj2EqAAm9TWMApAlIBsyoYIw444AA/p4r/VbD6AERwe1HSdMWAJqhRqqzHKoANHmsMaaJREA//SQ/k6K/gBkCz8DmcjygAqqTpVZqZDAADY+JvEmlMACuYAYDUp/EAMhIB3ZFE/oAq1KA4X4UHgAqGycwi+CagCX5fJ5R7AJADCFC4rodfFAHvHhwySS7qAavpatpJjBEAYsPcTj8CAgAWrlKubUguwBfhFjWl7ZWAH68tdhusOlAKbWOkNibyGAfFdL4FAB1IAAnyRPho0+YAAXoSRRcxGAD+tOLrY12oAEF1tFH0VseALo+GD6SO/8AXXCgEh4NaIAuvRZwz9CkgBBJyCwjRR4QD+u7gbQaP6AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=="
