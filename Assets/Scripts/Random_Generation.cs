using System.Collections.Generic;
using UnityEngine;

[DefaultExecutionOrder(50)]
public class Random_Generation : MonoBehaviour
{
    public GameObject[] world;
    public GameObject player;
    [Min(0.01f)] public float minDistance;
    [Min(0.01f)] public float maxDistance;
    [SerializeField] private int seed = 42;

    private readonly Queue<Transform> elements = new Queue<Transform>();
    private Camera viewCamera;
    private System.Random random;
    private float rightmostX;
    private float visibilityMargin = 5f;

    private void Start()
    {
        if (world == null || world.Length == 0 || player == null ||
            minDistance <= 0f || maxDistance < minDistance)
        {
            Debug.LogError("Decor generation requires a player, elements and an ordered positive spacing range.", this);
            enabled = false;
            return;
        }

        var ordered = new List<Transform>(world.Length);
        var unique = new HashSet<GameObject>();
        foreach (GameObject element in world)
        {
            if (element == null || !unique.Add(element))
            {
                Debug.LogError("Each decor element must be assigned exactly once.", this);
                enabled = false;
                return;
            }

            ordered.Add(element.transform);
            foreach (Renderer renderer in element.GetComponentsInChildren<Renderer>())
            {
                visibilityMargin = Mathf.Max(visibilityMargin, renderer.bounds.max.x - element.transform.position.x);
            }
        }

        ordered.Sort((a, b) => a.position.x.CompareTo(b.position.x));
        foreach (Transform element in ordered)
        {
            elements.Enqueue(element);
        }
        rightmostX = ordered[ordered.Count - 1].position.x;
        viewCamera = Camera.main;
        random = new System.Random(seed);
    }

    private void LateUpdate()
    {
        float recycleBefore = player.transform.position.x - visibilityMargin;
        if (viewCamera != null)
        {
            float cameraLeft = viewCamera.transform.position.x - viewCamera.orthographicSize * viewCamera.aspect;
            recycleBefore = Mathf.Min(recycleBefore, cameraLeft - visibilityMargin);
        }

        // Move the whole pool near the player after a discontinuous forward move.
        if (recycleBefore > rightmostX)
        {
            float shift = recycleBefore - rightmostX;
            foreach (Transform element in elements)
            {
                element.position += Vector3.right * shift;
            }
            rightmostX = recycleBefore;
        }

        int remaining = elements.Count;
        while (remaining-- > 0 && elements.Peek().position.x < recycleBefore)
        {
            Transform element = elements.Dequeue();
            rightmostX += Mathf.Lerp(minDistance, maxDistance, (float)random.NextDouble());
            Vector3 position = element.position;
            position.x = rightmostX;
            element.position = position;
            elements.Enqueue(element);
        }
    }
}
