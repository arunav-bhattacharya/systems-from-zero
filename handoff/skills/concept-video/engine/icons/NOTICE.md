# Where the signs in `engine/js/known.js` come from

| Signs | Source | Licence |
|---|---|---|
| Pod, control plane, Deployment, ReplicaSet, StatefulSet, DaemonSet, Job, CronJob, Autoscaler, Service, Ingress, Endpoints, Network policy, ConfigMap, Secret, volumes, StorageClass, Namespace, Custom resource, accounts, roles, Quota, Limits | Kubernetes Icons Set, The Kubernetes Authors: https://github.com/kubernetes/community/tree/master/icons | Apache 2.0 or CC BY 4.0, as you choose. Changed: the blue frame is gone, and the sign is white on a tile |
| etcd | CNCF artwork: https://github.com/cncf/artwork | Trademark rules of The Linux Foundation. Use it only to name etcd |
| containerd | CNCF artwork: https://github.com/cncf/artwork | Trademark rules of The Linux Foundation. Use it only to name containerd. Changed: the sign is white on a tile |
| Wheel of the cluster | Simple Icons | CC0. The Kubernetes logo is a trademark of The Linux Foundation. Use it only to name Kubernetes |
| Docker, and the whale on a container | Simple Icons | CC0. The logo belongs to Docker. Use it only to name Docker |
| The everyday things of a developer, container, image, cloud, restart, kube-proxy | Lucide: https://lucide.dev | ISC |
| API server, controller, scheduler, kubelet, node | Drawn for this set | - |

A page that shows these signs names the Kubernetes Icons Set one time, for example in its list of sources.

`make.py icons.json ../js/known.js` makes the file again. `tiles.cjs ../js/known.js pod,node:dead` gives tiles as plain SVG for a figure on a page. `iconpack.py FOLDER OUT.json` cleans new official SVG files first: it keeps only shapes, and no script, link or style comes through.
