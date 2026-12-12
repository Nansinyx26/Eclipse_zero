"""Lista a API Python do IK Rig / IK Retargeter desta versão da engine (roda no editor)."""
import unreal

for nome in ('IKRigController', 'IKRetargeterController', 'IKRetargetBatchOperation', 'IKRigDefinitionFactory',
             'IKRetargetFactory', 'RetargetSourceOrTarget', 'AutoMapChainType', 'AnimMontageFactory'):
    cls = getattr(unreal, nome, None)
    if cls is None:
        print('SONDA', nome, 'AUSENTE')
        continue
    membros = [m for m in dir(cls) if not m.startswith('_')]
    print('SONDA', nome, ' '.join(membros)[:1500])
