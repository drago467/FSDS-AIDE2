## How-to Guide

How to install DataHub:

```shell
conda create -n dh python=3.9
pip install -r requirements.txt
datahub docker quickstart
```

After running the command `datahub docker quickstart`, you can also see the `docker-compose` file under `$YOUR-HOME-DIR/.datahub/quickstart`.

Please refer more to [this tutorial](https://datahubproject.io/docs/quickstart/) for installation.

You should see the following image if everything goes well.
![Successful Installation](./imgs/successful_installation.png)

## Concepts 
There are some concepts of DataHub you shoud keep in mind: https://github.com/datahub-project/datahub/blob/master/docs/what-is-datahub/datahub-concepts.md